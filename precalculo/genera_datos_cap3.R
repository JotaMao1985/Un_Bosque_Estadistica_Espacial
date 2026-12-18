# =====================================================================
# genera_datos_cap3.R — el extracto del capítulo 3, alcanzable desde fuera
#
#   Estadística Espacial 2026-II (20929) · R3 · T3.3 (decisión D5 del
#   PLAN_Mejora_Capitulo3_Fase1.md)
#
# PARA QUÉ EXISTE
#
# Los bloques de código del capítulo 3 leían `datos/procesado/…` y
# `precalculo/salidas/…`, llamaban a `carga_municipios()`, hacían
# `source("precalculo/fuentes.R")` y `source("precalculo/geo.R")`, leían una
# caché `.rds` y, el de Python del módulo 5, importaba `audita_cap3`. Nada de
# eso viaja a GitHub Pages: quien copiaba un bloque desde el sitio no lo podía
# ejecutar (lec:C3-08, C3-09; par:C3-22, C3-23). Esto escribe en
# `entrega/datos/`, que sí se publica, lo MÍNIMO que los bloques y los
# ejercicios necesitan que no esté ya publicado por los capítulos 1 y 2:
#
#   cap3_municipios_conteo_puntaje.csv   divipola, n, punt: los 1 113 municipios
#                                        con estudiantes con puntaje (módulo 2,
#                                        ejercicio 2). Se llamaba «conteo_tasa»,
#                                        y el puntaje medio no es una tasa.
#   cap3_desercion_clases.csv            divipola y las cinco clasificaciones de
#                                        la deserción que calculó classInt
#                                        (módulo 4)
#   cap3_departamentos.csv               cod_dep, n_est: los 33 departamentos
#                                        (módulo 7)
#   cap3_municipios_edu_madre.csv        divipola, n, x, p: el agregado de los
#                                        módulos 8 y 10 y del ejercicio 3
#                                        (byte a byte el de precalculo/salidas)
#   cap3_saber11_submuestra.csv          divipola, estrato, punt_global: las 4 000
#                                        filas del ejercicio 4, solo con las
#                                        tres columnas que el ejercicio usa
#
# Y CINCO QUE NO ESCRIBE, PORQUE YA ESTÁN PUBLICADOS por los capítulos 1 y 2:
#
#   cap1_municipios.gpkg          un punto por municipio y la deserción
#                                 (módulos 1 y 6, ejercicio 1)
#   cap1_municipios_reina.gal     la vecindad de reina de los 1 122 municipios
#                                 (ejercicio 3)
#   cap1_nc.gpkg                  los condados de Carolina del Norte (módulo 3,
#                                 pestaña de Python)
#   cap2_municipios.gpkg          los polígonos municipales simplificados
#                                 (módulos 6 y 7, ejercicio 1)
#
# Aquí solo se LEEN y se comprueba (anclas) que siguen siendo, columna a columna
# y en el mismo orden, lo que `datos/procesado/` dice. Ningún archivo de
# `entrega/datos/` que ya existía se reescribe: los de los capítulos 1 y 2 y los
# de los talleres están repartidos.
#
# LO QUE CAMBIA EN UNA CIFRA (y dónde lo ve el estudiante)
#
# El módulo 7 disuelve los municipios en departamentos. Antes lo hacía sobre los
# polígonos completos (5 031 858 vértices, que no viajan); ahora lo hace sobre
# los de `cap2_municipios.gpkg`, simplificados a keep = 0.04. El bloque que
# compara el cartograma contiguo (`cartogram_cont`, 60 iteraciones) imprime lo
# que sale del extracto, y eso mueve su correlación en la cuarta cifra decimal.
# Las dos cifras salen de aquí, con LAS MISMAS operaciones que el bloque:
# `cifras$extracto` y `cifras$completo`. Las demás (el cartograma de Olson, el
# cartograma sin recorte, el 14.32 % de Bogotá) no se mueven, y lo comprueba un
# ancla.
#
# EL ORDEN DE LAS FILAS es el de `carga_municipios()`, el de `colombia_adm2.gpkg`.
#
# LA SUBMUESTRA DE SABER 11 (lo medido, para decidir)
#
# Son 4 000 estudiantes de 673 municipios; se publican TRES columnas, sin
# identificador alguno: el código del municipio del colegio, el estrato y el
# puntaje global. En 3 644 combinaciones distintas hay 3 387 filas que son las
# únicas de su combinación; y 408 municipios tienen una o dos filas (255 con una
# sola). Se mide aquí cada vez y viaja al JSON (`extracto$submuestra`), para que
# quien decida sobre la publicación lo tenga delante.
#
# CÓMO SE REGENERA
#
# Lo llama `genera_cap3.R` al final, justo antes de escribir el JSON, y guarda
# lo que mide en el campo `extracto` de `cap3_datos.json`. Suelto,
#
#     precalculo/rscript.sh precalculo/genera_datos_cap3.R
#
# reescribe el extracto y PARA si lo que mide no es lo que el JSON ya publicado
# dice. Las soluciones de los ejercicios (`genera_soluciones.R 3`) leen este
# extracto, así que se regeneran DESPUÉS.
#
# LICENCIAS — se redistribuye un derivado, y la atribución viaja con él (en el
# capítulo, junto a cada enlace; las licencias son las de
# `datos/procesado/procedencia.json` y de `precalculo/FUENTES.md`):
#   · deserción: Ministerio de Educación Nacional, CC BY-SA 4.0;
#   · Saber 11: ICFES, CC BY-SA 4.0;
#   · límites municipales: DANE (MGN) vía geoBoundaries, CC BY 4.0.
#
# Correr desde la carpeta del curso.
# =====================================================================

extracto_cap3 <- function(D, mun, nb, nc, destino = "entrega/datos", proc = "datos/procesado",
                          salidas = "precalculo/salidas") {
  suppressPackageStartupMessages({ library(sf); library(jsonlite); library(data.table)
                                   library(cartogram); library(spdep) })
  message("Extracto del capítulo 3 → ", destino)

  s2_antes <- suppressMessages(sf_use_s2())
  on.exit(suppressMessages(sf_use_s2(s2_antes)), add = TRUE)

  n_anclas <- 0L
  ancla <- function(cond, que) {
    n_anclas <<- n_anclas + 1L
    if (!isTRUE(cond)) stop("ANCLA ROTA (extracto del cap. 3) · ", que, call. = FALSE)
  }
  r10 <- function(x) round(as.numeric(x), 10)
  dir.create(destino, recursive = TRUE, showWarnings = FALSE)
  ruta <- function(f) file.path(destino, f)
  lee <- function(f, ...) data.table::fread(f, encoding = "UTF-8", showProgress = FALSE,
                                            colClasses = list(character = c("divipola", "cod_dep")), ...)

  # -------------------------------------------------------------------
  # 1. Lo que ya está publicado por los capítulos 1 y 2, y sigue siendo lo mismo
  # -------------------------------------------------------------------
  f_m1  <- ruta("cap1_municipios.gpkg"); f_gal <- ruta("cap1_municipios_reina.gal")
  f_nc  <- ruta("cap1_nc.gpkg");         f_m2  <- ruta("cap2_municipios.gpkg")
  for (f in c(f_m1, f_gal, f_nc, f_m2))
    ancla(file.exists(f), sprintf("falta %s: regenera los capítulos 1 y 2", basename(f)))

  m1 <- st_read(f_m1, quiet = TRUE)
  ancla(nrow(m1) == 1122L && identical(m1$divipola, mun$divipola),
        "cap1_municipios.gpkg no tiene los mismos 1 122 códigos y en el mismo orden que la capa completa")
  ancla(identical(as.numeric(m1$desercion), as.numeric(mun$desercion)),
        "la deserción de cap1_municipios.gpkg no es la de la capa completa")
  ancla(sum(is.finite(m1$desercion)) == 1121L, "los municipios con deserción ya no son 1 121")

  gal <- spdep::read.gal(f_gal, override.id = TRUE)
  ancla(length(gal) == length(nb) &&
          identical(lapply(gal, as.integer), lapply(nb, as.integer)),
        "la vecindad de cap1_municipios_reina.gal no es el grafo de reina de la capa completa")

  nc1 <- st_read(f_nc, quiet = TRUE)
  ancla(nrow(nc1) == 100L && identical(as.numeric(nc1$SID74), as.numeric(nc$SID74)),
        "cap1_nc.gpkg no trae el SID74 de sf::nc")

  m2 <- st_read(f_m2, quiet = TRUE)
  ancla(nrow(m2) == 1122L && st_crs(m2)$epsg == 9377L && identical(m2$divipola, mun$divipola) &&
          all(c("divipola", "municipio", "departamento") %in% names(m2)),
        "cap2_municipios.gpkg ya no es la capa municipal simplificada que el capítulo 2 publica")

  # -------------------------------------------------------------------
  # 2. Los cinco archivos nuevos
  # -------------------------------------------------------------------
  f_pun <- ruta("cap3_municipios_conteo_puntaje.csv")
  f_cla <- ruta("cap3_desercion_clases.csv")
  f_dep <- ruta("cap3_departamentos.csv")
  f_edu <- ruta("cap3_municipios_edu_madre.csv")
  f_sub <- ruta("cap3_saber11_submuestra.csv")

  s_pun <- lee(file.path(salidas, "cap3_municipios_conteo_tasa.csv"))
  fwrite(s_pun[, .(divipola, n, punt)], f_pun)
  s_cla <- lee(file.path(salidas, "cap3_desercion.csv"))
  fwrite(s_cla[, .(divipola, clase_equal, clase_quantile, clase_fisher, clase_sd, clase_headtails)], f_cla)
  s_dep <- lee(file.path(salidas, "cap3_departamentos.csv"))
  fwrite(s_dep[, .(cod_dep, n_est)], f_dep)
  file.copy(file.path(salidas, "cap3_municipios_edu_madre.csv"), f_edu, overwrite = TRUE)

  # La submuestra: solo las tres columnas del ejercicio 4, y el código con sus
  # cinco caracteres (el archivo de datos/procesado lo guarda como entero y
  # pierde el cero de Antioquia).
  sub0 <- fread(file.path(proc, "saber11_20224_submuestra.csv"), encoding = "UTF-8", showProgress = FALSE)
  ancla(all(c("divipola", "estrato", "punt_global") %in% names(sub0)), "la submuestra ya no trae las tres columnas")
  sub1 <- sub0[, .(divipola = sprintf("%05d", as.integer(divipola)), estrato, punt_global)]
  ancla(nrow(sub1) == 4000L && !anyNA(sub1), "la submuestra ya no son 4 000 filas completas")
  fwrite(sub1, f_sub)

  # -------------------------------------------------------------------
  # 3. Las anclas: se RELEE lo escrito
  # -------------------------------------------------------------------
  message("  anclas sobre lo escrito")
  pun <- lee(f_pun); cla <- lee(f_cla); dep <- lee(f_dep); edu <- lee(f_edu); sub <- lee(f_sub)
  ancla(identical(names(pun), c("divipola", "n", "punt")) && nrow(pun) == 1113L &&
          identical(pun$divipola, s_pun$divipola) && identical(pun$n, s_pun$n) &&
          identical(pun$punt, s_pun$punt),
        "cap3_municipios_conteo_puntaje.csv no es lo que precalculo/salidas dice")
  ancla(identical(names(cla), c("divipola", "clase_equal", "clase_quantile", "clase_fisher", "clase_sd",
                                "clase_headtails")) && nrow(cla) == 1121L &&
          identical(cla$divipola, s_cla$divipola) &&
          all(vapply(names(cla)[-1], function(k) identical(cla[[k]], s_cla[[k]]), logical(1))),
        "cap3_desercion_clases.csv no es lo que precalculo/salidas dice")
  ancla(identical(names(dep), c("cod_dep", "n_est")) && nrow(dep) == 33L &&
          identical(dep$n_est, s_dep$n_est) && all(dep$cod_dep %in% substr(mun$divipola, 1, 2)),
        "cap3_departamentos.csv no es lo que precalculo/salidas dice")
  ancla(unname(tools::md5sum(f_edu)) == unname(tools::md5sum(file.path(salidas, "cap3_municipios_edu_madre.csv"))) &&
          identical(names(edu), c("divipola", "n", "x", "p")) && nrow(edu) == 1114L,
        "cap3_municipios_edu_madre.csv no es el de precalculo/salidas")
  ancla(identical(names(sub), c("divipola", "estrato", "punt_global")) && nrow(sub) == 4000L &&
          all(nchar(sub$divipola) == 5L),
        "cap3_saber11_submuestra.csv no es la submuestra con sus tres columnas")
  # Los códigos de los CSV existen en el mapa, salvo el huérfano de Belén de Bajirá, que el
  # capítulo cuenta como tal (módulo 11).
  ancla(all(pun$divipola %in% mun$divipola), "hay municipios con puntaje que no están en el mapa")
  ancla(identical(sort(setdiff(edu$divipola, mun$divipola)), "27086"),
        "el huérfano de edu_madre ya no es solo Belén de Bajirá (27086)")
  # Lo que el módulo 7 y el ejercicio 3 casan por código
  ancla(sum(dep$n_est) == D$m7$total_estudiantes, "los estudiantes por departamento no cuadran con el módulo 7")

  # -------------------------------------------------------------------
  # 4. Las cifras de los bloques del módulo 7, CON LAS OPERACIONES DEL BLOQUE,
  #    sobre el extracto (polígonos de cap2) y sobre el completo
  # -------------------------------------------------------------------
  message("  cifras del módulo 7, sobre el extracto y sobre el completo")
  cifras_de <- function(poligonos) {
    poligonos$cod_dep <- substr(poligonos$divipola, 1, 2)
    d <- aggregate(poligonos[, "cod_dep"], by = list(cod_dep = poligonos$cod_dep), FUN = function(z) z[1])
    d <- d[, "cod_dep"]
    d$n_est <- dep$n_est[match(d$cod_dep, dep$cod_dep)]
    olson <- function(x, v) {
      a <- as.numeric(st_area(x)); dd <- v / a; k <- sqrt(dd / max(dd))
      g <- st_geometry(x); ctr <- st_centroid(g, of_largest_polygon = TRUE)
      st_geometry(x) <- st_sfc(lapply(seq_along(g), function(i) {
        c0 <- st_coordinates(ctr[i])[1, 1:2]; (g[[i]] - c0) * k[i] + c0 }), crs = st_crs(x))
      x
    }
    r_olson <- cor(as.numeric(st_area(olson(d, d$n_est))), d$n_est)
    c60 <- cartogram_cont(d, "n_est", itermax = 60, verbose = FALSE)
    r_c60 <- cor(as.numeric(st_area(c60)), d$n_est)
    d2 <- st_simplify(d, dTolerance = 2000, preserveTopology = TRUE)
    n60 <- cartogram_cont(d2, "n_est", itermax = 60, prepare = "none", verbose = FALSE)
    r_n60 <- cor(as.numeric(st_area(n60)), d$n_est)
    a0 <- as.numeric(st_area(d)); b <- which(d$cod_dep == "11")
    list(r_olson = r10(r_olson), r_contiguo_60 = r10(r_c60), r_sin_recorte = r10(r_n60),
         bogota_area_pct = r10(100 * a0[b] / sum(a0)),
         bogota_est_pct = r10(100 * d$n_est[b] / sum(d$n_est)),
         bogota_olson_pct = r10(100 * as.numeric(st_area(olson(d, d$n_est)))[b] /
                                  sum(as.numeric(st_area(olson(d, d$n_est))))),
         n_vertices = nrow(st_coordinates(poligonos)))
  }
  ce <- cifras_de(m2)
  cc <- cifras_de(mun)
  # Lo que el capítulo publica de los polígonos completos es lo que sale del completo.
  ancla(abs(cc$r_contiguo_60 - D$m7$cartogramas[[3]]$corr) < 1e-8 && D$m7$cartogramas[[3]]$itermax == 60L,
        "el cartograma contiguo (60 iteraciones) del completo no es el publicado en m7")
  ancla(abs(cc$bogota_est_pct - D$m7$prepare_contiguo$bogota_est_pct) < 1e-8,
        "la parte de Bogotá en estudiantes no es la publicada en m7")
  # LO QUE EL TEXTO DECLARA DEL EXTRACTO: Olson sigue en 1, el cartograma sin recorte en 0.9991 y
  # Bogotá en 0.14 / 14.32 / 14.32; solo se mueve el contiguo.
  ancla(abs(ce$r_olson - 1) < 1e-9, "Olson ya no da 1 con el extracto")
  ancla(round(ce$r_sin_recorte, 4) == round(cc$r_sin_recorte, 4), "el cartograma sin recorte cambia con el extracto")
  ancla(round(ce$bogota_area_pct, 2) == round(cc$bogota_area_pct, 2) &&
          round(ce$bogota_olson_pct, 2) == round(cc$bogota_olson_pct, 2) &&
          round(ce$bogota_est_pct, 2) == round(cc$bogota_est_pct, 2),
        "las partes de Bogotá cambian con el extracto")

  # -------------------------------------------------------------------
  # 5. La submuestra, medida
  # -------------------------------------------------------------------
  comb <- sub[, .N, by = .(divipola, estrato, punt_global)]
  por_mun <- sub[, .N, by = divipola]
  submuestra <- list(
    filas = nrow(sub), municipios = nrow(por_mun),
    combinaciones_distintas = nrow(comb),
    filas_unicas_en_su_combinacion = as.integer(sum(comb$N == 1L)),
    municipios_con_1_fila = as.integer(sum(por_mun$N == 1L)),
    municipios_con_2_filas = as.integer(sum(por_mun$N == 2L)),
    municipios_con_1_o_2 = as.integer(sum(por_mun$N <= 2L)),
    max_filas_un_municipio = as.integer(max(por_mun$N)))

  # -------------------------------------------------------------------
  # 6. Lo que el capítulo publica del extracto
  # -------------------------------------------------------------------
  ficha <- function(f, filas, columnas, que, nuevo = TRUE) {
    b <- file.size(f)
    list(archivo = basename(f), ruta = f, que = que, nuevo = nuevo, filas = as.integer(filas),
         columnas = as.list(columnas), bytes = b,
         kb = as.integer(round(b / 1e3)), mb = round(b / 1e6, 1))
  }
  sin_geom <- function(x) setdiff(names(x), attr(x, "sf_column"))
  # -------------------------------------------------------------------
  # 5b. El cero inicial del DIVIPOLA (R3 · V-02, verificación). Quien lee estos CSV sin decir que `divipola` es texto
  # recibe un entero (5001, no «05001»), y el cruce con los polígonos pierde sin error ni aviso los municipios cuyo
  # código empieza por 0. Se mide aquí con las mismas dos órdenes que un lector sin cuidado escribiría.
  # -------------------------------------------------------------------
  cruza <- function(f, leer_como_texto) {
    d <- if (leer_como_texto) utils::read.csv(f, colClasses = c(divipola = "character")) else utils::read.csv(f)
    list(d = d, cruce = nrow(merge(st_drop_geometry(m2)["divipola"], d, by = "divipola")))
  }
  mal_pun <- cruza(f_pun, FALSE); bien_pun <- cruza(f_pun, TRUE)
  mal_edu <- cruza(f_edu, FALSE); bien_edu <- cruza(f_edu, TRUE)
  ancla(is.integer(mal_pun$d$divipola) && is.integer(mal_edu$d$divipola),
        "leído sin colClasses, `divipola` ya no entra como entero: la advertencia del capítulo cambia")
  con_cero <- startsWith(pun$divipola, "0")
  ancla(sum(con_cero) > 0 && bien_pun$cruce == nrow(pun) && mal_pun$cruce == nrow(pun) - sum(con_cero) &&
          bien_edu$cruce == bien_pun$cruce && mal_edu$cruce == mal_pun$cruce,
        "leído como número, el cruce con los polígonos pierde exactamente los municipios con cero inicial, en los dos archivos")
  cod_cero <- sort(unique(m2$divipola[startsWith(m2$divipola, "0")]))
  deptos_cero <- sort(unique(m2$departamento[startsWith(m2$divipola, "0")]))
  ancla(identical(sort(unique(substr(cod_cero, 1, 2))), c("05", "08")) && length(deptos_cero) == 2L &&
          all(startsWith(m2$divipola[m2$departamento %in% deptos_cero], "0")),
        "los códigos con cero inicial son los de dos departamentos enteros (05 y 08)")
  dep_mal <- utils::read.csv(f_dep)
  ancla(is.integer(dep_mal$cod_dep) && sum(startsWith(dep$cod_dep, "0")) == 2L &&
          sum(!(dep$cod_dep %in% as.character(dep_mal$cod_dep))) == 2L,
        "leído como número, `cod_dep` pierde el cero inicial de Antioquia y Atlántico")
  ej <- cod_cero[1]
  codigo_texto <- list(
    ejemplo = list(texto = ej, numero = as.integer(ej), municipio = m2$municipio[match(ej, m2$divipola)]),
    n_con_puntaje = nrow(pun), n_cruzan_leido_como_numero = mal_pun$cruce, n_pierde = nrow(pun) - mal_pun$cruce,
    n_edu_madre = nrow(edu), n_cruzan_edu_leido_como_numero = mal_edu$cruce,
    n_pierde_edu_madre = bien_edu$cruce - mal_edu$cruce,
    departamentos_con_cero = as.list(deptos_cero), prefijos_con_cero = list("05", "08"),
    n_departamentos_con_cero = sum(startsWith(dep$cod_dep, "0")))

  E <- list(
    carpeta = destino,
    codigo_texto = codigo_texto,
    # los cinco nuevos
    conteo_puntaje = ficha(f_pun, nrow(pun), names(pun), "estudiantes y puntaje medio por municipio"),
    clases = ficha(f_cla, nrow(cla), names(cla), "las cinco clasificaciones de la deserción"),
    departamentos = ficha(f_dep, nrow(dep), names(dep), "estudiantes por departamento"),
    edu_madre = ficha(f_edu, nrow(edu), names(edu), "educación de la madre y puntaje por municipio"),
    submuestra = c(ficha(f_sub, nrow(sub), names(sub), "submuestra de Saber 11"), list(medida = submuestra)),
    # los cuatro de los capítulos 1 y 2, sin tocar
    municipios_puntos = c(ficha(f_m1, nrow(m1), sin_geom(m1), "reutilizado del capítulo 1", FALSE),
                          list(n_desercion = as.integer(sum(is.finite(m1$desercion))))),
    reina = ficha(f_gal, length(gal), "vecindad de reina", "reutilizado del capítulo 1", FALSE),
    nc = ficha(f_nc, nrow(nc1), sin_geom(nc1), "reutilizado del capítulo 1", FALSE),
    municipios_poligonos = c(ficha(f_m2, nrow(m2), sin_geom(m2), "reutilizado del capítulo 2", FALSE),
                             list(crs_epsg = 9377L)),
    # Las cifras de los bloques del módulo 7, del extracto y del completo.
    cifras = list(extracto = ce, completo = cc))
  nuevos <- c(f_pun, f_cla, f_dep, f_edu, f_sub)
  E$mb_nuevos <- round(sum(file.size(nuevos)) / 1e6, 2)
  E$kb_nuevos <- as.integer(round(sum(file.size(nuevos)) / 1e3))
  for (k in c("conteo_puntaje", "clases", "departamentos", "edu_madre", "submuestra", "municipios_puntos",
              "reina", "nc", "municipios_poligonos"))
    message(sprintf("   %-34s %9.0f B · %d filas", E[[k]]$archivo, E[[k]]$bytes, E[[k]]$filas))
  message(sprintf("   módulo 7: contiguo %.6f con el extracto, %.6f con el completo", ce$r_contiguo_60, cc$r_contiguo_60))
  message(sprintf("   %d anclas, todas en pie · %.0f KB nuevos", n_anclas, E$kb_nuevos))
  E$n_anclas <- n_anclas
  E
}

# Suelto: reescribe y comprueba contra lo publicado, sin tocar el JSON.
if (sys.nframe() == 0L) {
  source("precalculo/utf8.R")
  source("precalculo/fuentes.R")
  suppressPackageStartupMessages({ library(sf); library(spdep); library(data.table) })
  D <- jsonlite::fromJSON("precalculo/salidas/cap3_datos.json", simplifyVector = FALSE)
  if (is.null(D$extracto)) stop("cap3_datos.json no tiene el campo `extracto`: regenera con genera_cap3.R")
  mun <- carga_municipios(proc = "datos/procesado")
  nb <- readRDS(file.path("precalculo", "cache", sprintf("nb_reina_%d.rds", nrow(mun))))
  nc <- st_read(system.file("shape/nc.shp", package = "sf"), quiet = TRUE)
  E <- extracto_cap3(D, mun, nb, nc)
  clave <- function(x) vapply(c("conteo_puntaje", "clases", "departamentos", "edu_madre", "submuestra"),
                              function(k) paste(x[[k]]$archivo, x[[k]]$filas, x[[k]]$bytes), character(1))
  if (!identical(clave(E), clave(D$extracto)))
    stop("el extracto escrito no es el que cap3_datos.json publica: regenera con genera_cap3.R")
  message("El extracto coincide con lo que publica cap3_datos.json.")
}
