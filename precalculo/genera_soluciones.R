# =====================================================================
# genera_soluciones.R — los ejercicios guiados, con solución calculada
#
# Material de Estadística Espacial 2026-II (20929). T1.1 (capítulo 1).
#
# CÓMO ESTÁ ORGANIZADO, Y POR QUÉ NO ES UN SOLO ARCHIVO GIGANTE.
#
# En Diseño de Experimentos este guion acabó con 5 468 líneas y los diez
# capítulos dentro. Aquí cada capítulo aporta una SECCIÓN y escribe su
# propio JSON (`capN_soluciones.json`), de modo que regenerar el capítulo
# 1 no obliga a recalcular los otros nueve ni a leerlos para encontrar el
# suyo. La sección que toca se elige con el argumento de la línea de
# órdenes; sin argumento se hacen todas las que existan.
#
#     precalculo/rscript.sh precalculo/genera_soluciones.R 1
#
# LA REGLA: ninguna solución se escribe a mano. El enunciado sí es texto,
# pero todas las cifras de la solución —incluidos los pasos intermedios—
# salen de ejecutar R aquí. Un ejercicio cuya solución esté escrita de
# memoria es una errata esperando a que un estudiante la encuentre.
# =====================================================================

suppressPackageStartupMessages({
  library(sf)
  library(sp)
  library(spdep)
  library(HistData)
  library(jsonlite)
})

AQUI <- "precalculo"
source(file.path(AQUI, "utf8.R"))
source(file.path(AQUI, "fuentes.R"))

SALIDAS <- file.path(AQUI, "salidas")
dir.create(SALIDAS, showWarnings = FALSE, recursive = TRUE)

SEMILLA <- 2026L
r10 <- function(x) round(as.numeric(x), 10)

args <- commandArgs(trailingOnly = TRUE)
CAPS <- if (length(args)) as.integer(args) else 1L

# =====================================================================
# CAPÍTULO 1 — «Datos espaciales y la primera ley de la geografía»
# =====================================================================
solucion_cap1 <- function() {
  message("Capítulo 1 · los ocho ejercicios guiados")
  set.seed(SEMILLA)
  E <- list()

  # -------------------------------------------------------------------
  # E1 · Snow sin la bomba de Broad Street
  #
  # El ejercicio no repite el módulo 1: lo lleva un paso más allá. Si el
  # argumento de Snow es que las muertes se apiñan alrededor de UNA bomba,
  # entonces quitar esa bomba del mapa tiene que dejar a sus muertes
  # notablemente más lejos de la siguiente. Y eso se mide.
  # -------------------------------------------------------------------
  message("  E1 · Snow")
  data(Snow.deaths); data(Snow.pumps)
  muertes <- as.matrix(Snow.deaths[, c("x", "y")])
  bombas  <- as.matrix(Snow.pumps[,  c("x", "y")])
  i_broad <- which(Snow.pumps$label == "Broad St")

  dmat <- as.matrix(dist(rbind(muertes, bombas)))[
    seq_len(nrow(muertes)), nrow(muertes) + seq_len(nrow(bombas))]
  cerca <- max.col(-dmat, ties.method = "first")
  d_min <- dmat[cbind(seq_len(nrow(dmat)), cerca)]

  # El mismo cálculo sin la columna de Broad Street
  dsin <- dmat[, -i_broad, drop = FALSE]
  cerca_sin <- max.col(-dsin, ties.method = "first")
  d_min_sin <- dsin[cbind(seq_len(nrow(dsin)), cerca_sin)]

  suyas <- cerca == i_broad      # las 359 muertes de la celda de Broad St
  otras <- !suyas
  factor_obs <- mean(d_min_sin[suyas]) / mean(d_min[suyas])

  # R5 · T5.2 (P-06): EL FACTOR NECESITA SU REFERENCIA. Retirar CUALQUIER
  # bomba aleja a las muertes de su celda —el cociente es mayor que 1 por
  # construcción—, así que un 2,07 suelto no dice cuánto es dato y cuánto es
  # la posición de las trece bombas. Se le ponen dos referencias, las dos con
  # la misma función que el estudiante ve en la solución:
  #   (b) el mismo cociente en las otras celdas, con las muertes reales;
  #   (c) un nulo: las 578 muertes recolocadas al azar en el rectángulo que
  #       las encierra, y el cociente de las que caen en la celda de Broad St.
  # `factor_celda(p, j)` devuelve, para los puntos `p` cuya bomba más próxima
  # es la `j`: cuántos son, su distancia media a esa bomba y su distancia
  # media a la más próxima de las otras doce.
  factor_celda <- function(p, j) {
    d <- sqrt(outer(p[, 1], bombas[, 1], "-")^2 + outer(p[, 2], bombas[, 2], "-")^2)
    suyas <- max.col(-d, ties.method = "first") == j
    if (!any(suyas)) return(c(n = 0, con = NA, sin = NA))
    c(n = sum(suyas), con = mean(d[suyas, j]),
      sin = mean(apply(d[suyas, -j, drop = FALSE], 1, min)))
  }
  # La función nueva tiene que dar lo que el cálculo de arriba ya publicaba.
  fb <- factor_celda(muertes, i_broad)
  stopifnot(fb[["n"]] == sum(suyas),
            abs(fb[["con"]] - mean(d_min[suyas])) < 1e-9,
            abs(fb[["sin"]] - mean(d_min_sin[suyas])) < 1e-9)

  # (b) Las otras doce bombas, con las muertes reales.
  etiquetas <- as.character(Snow.pumps$label)
  celdas <- lapply(setdiff(seq_len(nrow(bombas)), i_broad), function(j) {
    f <- factor_celda(muertes, j)
    list(bomba = etiquetas[j], muertes = as.integer(f[["n"]]),
         factor = if (f[["n"]] > 0) r10(f[["sin"]] / f[["con"]]) else NA_real_)
  })
  con_muertes <- Filter(function(c) c$muertes > 0, celdas)
  f_celdas <- vapply(con_muertes, function(c) c$factor, numeric(1))
  c_min <- con_muertes[[which.min(f_celdas)]]
  c_max <- con_muertes[[which.max(f_celdas)]]
  # La lectura dice que todas pasan de 1 y que ninguna llega a la de Broad St.
  if (!all(f_celdas > 1) || !all(f_celdas < factor_obs))
    stop("E1: alguna otra celda no pasa de 1 o alcanza el factor de Broad Street; reescribe la lectura")

  # (c) El nulo. El rectángulo es el de las propias muertes, que es uno de los
  # marcos del módulo 1; y el generador es el de R por defecto.
  NREC_E1 <- 9999L
  SEM_NULO_E1 <- SEMILLA + 970L
  caja_e1 <- c(range(muertes[, 1]), range(muertes[, 2]))
  set.seed(SEM_NULO_E1)
  nulo <- t(replicate(NREC_E1, factor_celda(
    cbind(runif(nrow(muertes), caja_e1[1], caja_e1[2]),
          runif(nrow(muertes), caja_e1[3], caja_e1[4])), i_broad)))
  stopifnot(all(nulo[, "n"] > 0))
  f_nulo <- nulo[, "sin"] / nulo[, "con"]
  n_ge_e1 <- sum(f_nulo >= factor_obs)
  p_e1 <- (n_ge_e1 + 1) / (NREC_E1 + 1)
  z_e1 <- (factor_obs - mean(f_nulo)) / sd(f_nulo)
  con_vs_nulo <- 100 * (mean(d_min[suyas]) / mean(nulo[, "con"]) - 1)
  sin_vs_nulo <- 100 * (mean(d_min_sin[suyas]) / mean(nulo[, "sin"]) - 1)
  exceso_nulo <- 100 * (factor_obs / mean(f_nulo) - 1)
  # Lo que la lectura AFIRMA y aquí se guarda: la geometría sola ya aleja
  # (media del nulo bien por encima de 1), el observado queda por encima del
  # nulo y no es ruido, y el exceso está en la distancia a la propia bomba,
  # no en la distancia a la siguiente.
  if (!(mean(f_nulo) > 1.5) || !(z_e1 > 3) || !(p_e1 < 0.01) ||
      !(factor_obs > quantile(f_nulo, 0.99)))
    stop("E1: el nulo ya no deja el observado claramente por encima; reescribe la lectura")
  if (!(con_vs_nulo < 0) || !(abs(sin_vs_nulo) < abs(con_vs_nulo) / 3))
    stop("E1: el exceso ya no está en la distancia a la propia bomba; reescribe la lectura")
  if (!((mean(f_nulo) - 1) > (factor_obs - mean(f_nulo))))
    stop("E1: la geometría ya no pone la mayor parte del alejamiento; reescribe la lectura")

  # Ronda 2 (V-03): EL NULO DEL MÓDULO 1 NO ES ESTE. Allí las muertes se
  # recolocan sobre las CALLES; aquí, en un rectángulo, que es lo que se puede
  # hacer también con el CSV de la pestaña de Python. Se repite sobre las
  # calles (`Snow.streets`: cada par de puntos seguidos de una calle es un
  # tramo, y un tramo se elige con probabilidad proporcional a su longitud)
  # para medir qué aguanta el cambio de marco y qué no: la MEDIA aguanta, el
  # valor p no. La lectura dice las dos cosas, y aquí se guardan.
  data(Snow.streets)
  i_tr <- which(diff(Snow.streets$street) == 0)
  tr_a <- as.matrix(Snow.streets[i_tr, c("x", "y")])
  tr_b <- as.matrix(Snow.streets[i_tr + 1L, c("x", "y")])
  tr_largo <- sqrt(rowSums((tr_b - tr_a)^2))
  SEM_CALLES_E1 <- SEMILLA + 971L
  set.seed(SEM_CALLES_E1)
  nulo_c <- t(replicate(NREC_E1, {
    k <- sample(length(tr_largo), nrow(muertes), replace = TRUE, prob = tr_largo)
    factor_celda(tr_a[k, ] + runif(nrow(muertes)) * (tr_b[k, ] - tr_a[k, ]), i_broad)
  }))
  stopifnot(all(nulo_c[, "n"] > 0))
  f_nulo_c <- nulo_c[, "sin"] / nulo_c[, "con"]
  n_ge_c <- sum(f_nulo_c >= factor_obs)
  p_c <- (n_ge_c + 1) / (NREC_E1 + 1)
  if (!(abs(mean(f_nulo_c) / mean(f_nulo) - 1) < 0.02))
    stop("E1: la media del nulo ya no aguanta el cambio del rectángulo a las calles; reescribe la lectura")
  if (!(p_c > 5 * p_e1) || !(p_c < 0.05) || !(sd(f_nulo_c) > sd(f_nulo)) ||
      !(mean(nulo_c[, "n"]) < mean(nulo[, "n"])))
    stop("E1: el valor p sobre las calles ya no es claramente mayor que en el rectángulo, o la razón ",
         "que da la lectura (menos muertes en la celda, más dispersión) ya no vale")
  if (!(mean(d_min[suyas]) < mean(nulo_c[, "con"])))
    stop("E1: sobre las calles las muertes recolocadas ya no quedan más lejos de la bomba que las reales")

  f5 <- function(x) sprintf("%.5f", x)
  fino <- function(x) format(as.integer(x), big.mark = " ")
  alcanzan <- if (n_ge_e1 == 0L) {
    paste0("ninguna de las ", fino(NREC_E1), " recolocaciones lo alcanza")
  } else if (n_ge_e1 == 1L) {
    paste0("solo una de las ", fino(NREC_E1), " recolocaciones lo alcanza")
  } else {
    paste0("solo ", n_ge_e1, " de las ", fino(NREC_E1), " recolocaciones lo alcanzan")
  }

  E$e1 <- list(
    titulo = "Quitarle a Snow su bomba",
    modulos = list(1L),
    enunciado = paste0(
      "Con `HistData::Snow.deaths` y `Snow.pumps`, calcula para cada muerte ",
      "la bomba más próxima. Las distancias van en las unidades del plano; ",
      "lo que se compara son cocientes, que no dependen de la unidad. ",
      "(a) Repite el cálculo ELIMINANDO la bomba de Broad Street de la lista. ",
      "¿Cuántas veces más lejos quedan de una bomba las muertes que la ",
      "tenían como más próxima? (b) Ese cociente es mayor que 1 con cualquier ",
      "bomba que se retire. Calcúlalo para cada una de las otras ",
      nrow(bombas) - 1L, ", con las muertes de su celda. (c) Recoloca las ",
      nrow(muertes), " muertes al azar dentro del rectángulo que las ",
      "encierra, ", fino(NREC_E1), " veces (semilla ", SEM_NULO_E1, "), y ",
      "calcula cada vez el cociente de (a) con las que caen en la celda de ",
      "Broad Street. Repítelo recolocándolas sobre las calles ",
      "(`Snow.streets`, semilla ", SEM_CALLES_E1, "), que es como las ",
      "recoloca el módulo 1: ¿qué cambia y qué no? (d) Del cociente de (a), ",
      "¿qué parte pone la posición de las bombas y qué parte pone el dato? ",
      "¿Y qué mezcla esa segunda parte?"),
    pasos = list(
      list(paso = "Muertes y bombas leídas",
           valor = sprintf("%d muertes, %d bombas", nrow(muertes), nrow(bombas))),
      list(paso = "Muertes cuya bomba más próxima es Broad Street",
           valor = as.integer(sum(suyas))),
      list(paso = "Distancia media a su bomba, con Broad Street",
           valor = r10(mean(d_min[suyas]))),
      list(paso = "Distancia media a su bomba, sin Broad Street",
           valor = r10(mean(d_min_sin[suyas]))),
      list(paso = "(a) Cuánto se alejan esas muertes (factor)",
           valor = r10(factor_obs)),
      list(paso = "(b) Otras celdas con alguna muerte",
           valor = as.integer(length(con_muertes))),
      list(paso = sprintf("(b) Factor menor: %s, %d muertes", c_min$bomba, c_min$muertes),
           valor = c_min$factor),
      list(paso = sprintf("(b) Factor mayor: %s, %d muertes", c_max$bomba, c_max$muertes),
           valor = c_max$factor),
      list(paso = "(c) Factor medio con las muertes recolocadas",
           valor = r10(mean(f_nulo))),
      list(paso = "(c) Desviación típica de ese factor",
           valor = r10(sd(f_nulo))),
      list(paso = "(c) Recolocaciones que alcanzan el observado",
           valor = as.integer(n_ge_e1)),
      list(paso = "(c) Valor p", valor = r10(p_e1)),
      list(paso = "(c) Factor medio, recolocando sobre las calles",
           valor = r10(mean(f_nulo_c))),
      list(paso = "(c) Sobre las calles, alcanzan el observado",
           valor = as.integer(n_ge_c)),
      list(paso = "(c) Valor p, sobre las calles", valor = r10(p_c)),
      list(paso = "(d) Observado sobre recolocado (factor)",
           valor = r10(factor_obs / mean(f_nulo))),
      list(paso = "(d) Distancia a su bomba, recolocadas",
           valor = r10(mean(nulo[, "con"]))),
      list(paso = "(d) Distancia a la siguiente, recolocadas",
           valor = r10(mean(nulo[, "sin"])))
    ),
    solucion = list(
      n_suyas = as.integer(sum(suyas)),
      n_otras = as.integer(sum(otras)),
      d_con_broad_suyas = r10(mean(d_min[suyas])),
      d_sin_broad_suyas = r10(mean(d_min_sin[suyas])),
      factor_suyas = r10(factor_obs),
      d_con_broad_otras = r10(mean(d_min[otras])),
      d_sin_broad_otras = r10(mean(d_min_sin[otras])),
      factor_otras = r10(mean(d_min_sin[otras]) / mean(d_min[otras])),
      # La cifra que cierra el ejercicio
      exceso_pct = r10(100 * (factor_obs - 1)),
      n_muertes = as.integer(nrow(muertes)), n_bombas = as.integer(nrow(bombas)),
      # (b) la referencia de las otras celdas
      otras_celdas = list(
        n = as.integer(length(celdas)),
        n_con_muertes = as.integer(length(con_muertes)),
        por_bomba = celdas,
        minimo = c_min, maximo = c_max,
        n_alcanzan_broad = as.integer(sum(f_celdas >= factor_obs))),
      # (c) el nulo de las muertes recolocadas
      nulo = list(
        n_recolocaciones = NREC_E1, semilla = SEM_NULO_E1,
        caja = r10(caja_e1),
        media_factor = r10(mean(f_nulo)), sd_factor = r10(sd(f_nulo)),
        min_factor = r10(min(f_nulo)), max_factor = r10(max(f_nulo)),
        emc_media = r10(sd(f_nulo) / sqrt(NREC_E1)),
        n_mayor_o_igual = as.integer(n_ge_e1),
        p = r10(p_e1), z = r10(z_e1),
        # Lo que imprime quien lo haga con otro generador: la conclusión.
        umbral_geometria = 1.5, cuantil_pct = 99L,
        geometria_aleja = mean(f_nulo) > 1.5,
        observado_sobre_cuantil = factor_obs > quantile(f_nulo, 0.99, names = FALSE),
        media_n_celda = r10(mean(nulo[, "n"])),
        media_d_con = r10(mean(nulo[, "con"])),
        media_d_sin = r10(mean(nulo[, "sin"]))),
      # (c) el mismo nulo sobre las calles, el marco del módulo 1 (ronda 2)
      nulo_calles = list(
        n_recolocaciones = NREC_E1, semilla = SEM_CALLES_E1,
        n_tramos = as.integer(length(tr_largo)),
        media_factor = r10(mean(f_nulo_c)), sd_factor = r10(sd(f_nulo_c)),
        n_mayor_o_igual = as.integer(n_ge_c), p = r10(p_c),
        media_n_celda = r10(mean(nulo_c[, "n"])),
        media_d_con = r10(mean(nulo_c[, "con"])),
        media_d_sin = r10(mean(nulo_c[, "sin"]))),
      # (d) el reparto entre geometría y dato
      razon_sobre_nulo = r10(factor_obs / mean(f_nulo)),
      exceso_sobre_nulo_pct = r10(exceso_nulo),
      d_con_vs_nulo_pct = r10(con_vs_nulo),
      d_sin_vs_nulo_pct = r10(sin_vs_nulo)
    ),
    lectura = paste0(
      "(a) Al retirar la bomba de Broad Street, las ", sum(suyas),
      " muertes de su celda pasan de estar a ", f5(mean(d_min[suyas])),
      " de su bomba a estar a ", f5(mean(d_min_sin[suyas])),
      " de la siguiente: ", f5(factor_obs), " veces más lejos. Las demás ",
      "muertes no se mueven, porque retirar una bomba solo afecta a quien la ",
      "tenía como más próxima.",
      "\n\n(b) Ese cociente, solo, todavía no dice nada: retirar cualquier ",
      "bomba aleja a las muertes de su celda. En las otras ",
      length(con_muertes), " celdas con alguna muerte el cociente va de ",
      f5(c_min$factor), ", en ", c_min$bomba, " con ", c_min$muertes,
      " muertes, a ", f5(c_max$factor), ", en ", c_max$bomba, " con ",
      c_max$muertes, ". Ninguna llega al de Broad Street. Aun así, la mayor ",
      "tampoco es pequeña, y es una celda de la que nadie ha dicho nada.",
      "\n\n(c) La referencia que falta es lo que da la posición de las bombas ",
      "sin ningún brote. Con las ", nrow(muertes), " muertes recolocadas al ",
      "azar en su rectángulo, las que caen en la celda de Broad Street se ",
      "alejan en promedio ", f5(mean(f_nulo)), " veces al retirar la bomba, ",
      "con una desviación típica de ", f5(sd(f_nulo)), ". El observado queda ",
      f5(z_e1), " desviaciones típicas por encima, y ", alcanzan,
      ". Contando el dato como una recolocación más, el valor p queda en ",
      f5(p_e1), ".",
      "\n\nEse rectángulo no es el marco del módulo 1, que recoloca las ",
      "muertes sobre las calles. Hecho así, el factor medio es ",
      f5(mean(f_nulo_c)), ": la media apenas se entera del cambio. El valor ",
      "p sí: sobre las calles alcanzan el observado ", n_ge_c, " de las ",
      fino(NREC_E1), " recolocaciones, y el valor p pasa a ", f5(p_c),
      ". La razón no es que sean calles: es que las calles del plano llegan ",
      "mucho más lejos que el rectángulo de las muertes, como mide el módulo ",
      "1, y entonces caen menos muertes en la celda de Broad Street, ",
      f5(mean(nulo_c[, "n"])), " de media frente a ",
      f5(mean(nulo[, "n"])), ". Con menos muertes el cociente varía más: ",
      "su desviación típica es ", f5(sd(f_nulo_c)), ". El valor p, entonces, ",
      "se lee como el del módulo 1: depende del marco que se le ponga al ",
      "plano y de suponer que las muertes caen cada una por su cuenta, y lo ",
      "que se puede afirmar es que es pequeño con los dos marcos, no su ",
      "cifra. Lo que sí aguanta el cambio de marco es la media, y sobre ella ",
      "descansa el apartado (d).",
      "\n\n(d) De las ", f5(factor_obs), " veces, entonces, ", f5(mean(f_nulo)),
      " las pone la geometría: salen igual con muertes repartidas al azar. ",
      "El dato añade un ", f5(exceso_nulo), "\u00a0% sobre eso. Y se ve de ",
      "dónde sale. La distancia a la bomba siguiente es casi la misma con ",
      "las muertes reales que con las recolocadas, ", f5(mean(d_min_sin[suyas])),
      " frente a ", f5(mean(nulo[, "sin"])), ". Lo que cambia es la distancia ",
      "a la propia bomba: ", f5(mean(d_min[suyas])), " frente a ",
      f5(mean(nulo[, "con"])), ", un ", f5(abs(con_vs_nulo)), "\u00a0% menos. ",
      "Ese exceso es lo que un reparto al azar no explica, y un reparto al ",
      "azar ignora dos cosas a la vez: la bomba y dónde vivía la gente. Si ",
      "las casas se apiñaban alrededor de esa esquina, las muertes también ",
      "lo harían aunque el agua no tuviera nada que ver. Ninguno de los dos ",
      "nulos lo separa, porque ni el rectángulo ni las calles saben cuánta ",
      "gente vivía en cada sitio. Lo que el cálculo sostiene es, entonces, ",
      "esto: dentro de su celda, las muertes están más cerca de la bomba de ",
      "lo que estarían repartidas al azar. Es una afirmación sobre ",
      "posiciones. No distingue el agua de la densidad de casas ni de ",
      "cualquier otra cosa que hubiera en esa esquina: lo que hizo falta ",
      "además del mapa lo cuenta el módulo 1.")
  )

  # -------------------------------------------------------------------
  # E2 · El error estándar de la cobertura neta
  #
  # Es el experimento del módulo 4 sobre OTRA variable, para que el
  # estudiante no pueda copiar el resultado. Y con una pregunta añadida
  # que obliga a interpretar: ¿el intervalo ingenuo y el correcto llevan
  # a la misma conclusión sustantiva?
  # -------------------------------------------------------------------
  message("  E2 · El e.e. de la cobertura neta")
  # R3 · T3.5 (D9): el dato es el extracto PÚBLICO del capítulo, no
  # `carga_municipios()` sobre `datos/procesado/`, que no viaja: un ejercicio
  # que el estudiante no puede ejecutar no es un ejercicio. Mismas filas, en
  # el mismo orden y con los mismos valores (las anclas de
  # `genera_datos_cap1.R` lo comprueban), así que las cifras no cambian.
  ARCHIVO_MUN <- "entrega/datos/cap1_municipios.gpkg"
  muni <- st_read(ARCHIVO_MUN, quiet = TRUE)
  muni$dpto <- substr(muni$divipola, 1, 2)
  cob <- muni[!is.na(muni$cobertura), ]
  bloques <- split(cob$cobertura, cob$dpto)
  n <- nrow(cob)
  NB <- 4000L

  set.seed(SEMILLA + 900L)      # = SEM_E2_IID, que el enunciado publica
  b_iid <- replicate(NB, mean(sample(cob$cobertura, n, replace = TRUE)))
  set.seed(SEMILLA + 901L)      # = SEM_E2_BLQ
  b_blq <- replicate(NB, {
    e <- sample(seq_along(bloques), length(bloques), replace = TRUE)
    mean(unlist(bloques[e], use.names = FALSE))
  })
  ee_i <- sd(b_iid); ee_b <- sd(b_blq)
  media <- mean(cob$cobertura)
  z <- 1.959964
  # DÓNDE CAEN LAS RÉPLICAS (R1 · T1.6). Los dos intervalos se construyen
  # como media ± z·ee: comparten centro porque se centran en la media
  # muestral, no porque las réplicas lo hagan. Las del remuestreo por
  # departamentos NO tienen por qué promediar la media muestral: los
  # departamentos son de tamaños desiguales, cada réplica reúne un número
  # distinto de municipios y su media es un cociente de dos sumas
  # aleatorias. Con las 4 000 réplicas del ejercicio el desvío es en buena
  # parte ruido —con otra semilla puede cambiar de signo—, así que la
  # ESPERANZA de las réplicas se calcula aparte y con precisión, como en el
  # módulo 4 (`genera_cap1.R`, D.2b): remuestrear K bloques es sortear
  # cuántas veces sale cada uno, una multinomial. El sentido del desvío lo
  # pone ese cálculo, y se para si no supera holgadamente su error.
  desvio_b <- mean(b_blq) - media
  emc_b <- ee_b / sqrt(NB)
  esperanza_bloques <- function(sumas, tams, B, lote = 200000L) {
    K <- length(sumas); s1 <- 0; s2 <- 0
    stopifnot(B %% lote == 0)
    for (b in seq_len(B / lote)) {
      cnt <- rmultinom(lote, K, rep(1 / K, K))
      m <- as.vector(crossprod(cnt, sumas)) / as.vector(crossprod(cnt, tams))
      s1 <- s1 + sum(m); s2 <- s2 + sum(m^2)
    }
    med <- s1 / B
    list(media = med, emc = sqrt((s2 / B - med^2) / B))
  }
  NREP_ESP2 <- 2000000L
  estado_rng_e2 <- get(".Random.seed", envir = globalenv())
  set.seed(SEMILLA + 902L)
  esp2 <- esperanza_bloques(vapply(bloques, sum, numeric(1)), lengths(bloques), NREP_ESP2)
  assign(".Random.seed", estado_rng_e2, envir = globalenv())
  desvio_esp2 <- esp2$media - media
  if (!(abs(desvio_esp2) > 10 * esp2$emc))
    stop("E2: la esperanza de las réplicas por bloques no se separa de la media; reescribe la lectura")
  if (!(abs(mean(b_blq) - esp2$media) < 4 * emc_b))
    stop("E2: las réplicas del ejercicio no son compatibles con su esperanza")
  n_eff2 <- n * (ee_i / ee_b)^2
  f5e2 <- function(x) sprintf("%.5f", x)
  fino2 <- function(x) format(as.integer(x), big.mark = "\u202f")
  tramo2 <- function(v) sprintf("%.5f a %.5f", v[1], v[2])
  SEM_E2_IID <- SEMILLA + 900L
  SEM_E2_BLQ <- SEMILLA + 901L

  E$e2 <- list(
    titulo = "El intervalo de confianza que miente",
    modulos = list(4L),
    enunciado = paste(
      # Ronda 2 (V-08): no todos traen cobertura; los dos conteos, de R.
      paste0("Descarga `cap1_municipios.gpkg`: los ", fino2(nrow(muni)),
             " municipios, ", fino2(n), " de ellos con su cobertura neta",
             " (columna `cobertura`), y el código DIVIPOLA de cada uno",
             " (columna `divipola`), cuyos dos primeros dígitos son los que el",
             " módulo 4 usa para agrupar por departamento."),
      "Toma la cobertura neta municipal.",
      "Calcula (a) el error estándar de la media suponiendo",
      "independencia, por remuestreo de municipios uno a uno, y (b) el",
      "mismo error estándar remuestreando DEPARTAMENTOS enteros,",
      paste0("con ", fino2(NB), " réplicas cada uno (semillas ", SEM_E2_IID,
             " y ", SEM_E2_BLQ, "). Con"),
      "cada uno construye el intervalo normal al 95 % alrededor de la",
      "media de los municipios: la media más y menos el cuantil normal",
      "por el error estándar. Después identifica el conjunto de valores",
      "de referencia que el intervalo ingenuo descartaría y el de bloques",
      "no: ¿sobre qué coberturas objetivo",
      "llevarían los dos métodos a conclusiones OPUESTAS?"),
    pasos = list(
      list(paso = "Municipios con dato de cobertura", valor = as.integer(n)),
      list(paso = "Departamentos (bloques del remuestreo)",
           valor = as.integer(length(bloques))),
      list(paso = "Media de la cobertura neta (%)", valor = r10(media)),
      list(paso = "e.e. remuestreando municipios", valor = r10(ee_i)),
      list(paso = "e.e. remuestreando departamentos", valor = r10(ee_b)),
      list(paso = "Factor de subestimación", valor = r10(ee_b / ee_i)),
      # R5 · T5.2 (P-04): la respuesta a la pregunta del enunciado va en la
      # tabla. Los dos intervalos y los dos tramos en que uno llega y el otro
      # no. Van como texto «de a», con los cinco decimales del resto.
      list(paso = "IC al 95 %, municipios sueltos",
           valor = tramo2(media + c(-1, 1) * z * ee_i)),
      list(paso = "IC al 95 %, departamentos enteros",
           valor = tramo2(media + c(-1, 1) * z * ee_b)),
      list(paso = "Tramo de desacuerdo, por debajo",
           valor = tramo2(c(media - z * ee_b, media - z * ee_i))),
      list(paso = "Tramo de desacuerdo, por encima",
           valor = tramo2(c(media + z * ee_i, media + z * ee_b))),
      list(paso = "Municipios independientes a los que equivalen",
           valor = r10(n_eff2))
    ),
    solucion = list(
      archivo = ARCHIVO_MUN,
      n = as.integer(n), n_bloques = as.integer(length(bloques)), nboot = NB,
      semilla_iid = SEM_E2_IID, semilla_bloques = SEM_E2_BLQ,
      nivel_pct = 95L,
      media = r10(media),
      ee_iid = r10(ee_i), ee_bloques = r10(ee_b),
      factor = r10(ee_b / ee_i),
      n_eff = r10(n_eff2),
      # las medias de las réplicas: la de bloques no es la muestral
      media_replicas_iid = r10(mean(b_iid)),
      media_replicas_bloques = r10(mean(b_blq)),
      desvio_replicas_bloques = r10(desvio_b),
      emc_media_bloques = r10(emc_b),
      # y su esperanza, con precisión
      nrep_esperanza = NREP_ESP2,
      esperanza_replicas_bloques = r10(esp2$media),
      emc_esperanza = r10(esp2$emc),
      desvio_esperanza = r10(desvio_esp2),
      ic_iid = r10(media + c(-1, 1) * z * ee_i),
      ic_bloques = r10(media + c(-1, 1) * z * ee_b),
      ancho_iid = r10(2 * z * ee_i),
      ancho_bloques = r10(2 * z * ee_b),
      # La respuesta al enunciado: los dos tramos sobre los que los dos
      # métodos dicen cosas opuestas. Salen del propio cálculo, así que
      # no hay ningún valor de referencia elegido a conveniencia — que es
      # justo lo que haría falsa esta clase de ejercicio.
      zona_desacuerdo_inferior = r10(c(media - z * ee_b, media - z * ee_i)),
      zona_desacuerdo_superior = r10(c(media + z * ee_i, media + z * ee_b)),
      ancho_zona_desacuerdo = r10(2 * z * (ee_b - ee_i)),
      # Y la comprobación interna que hace que el ejercicio no pueda
      # salir mal sin avisar: el intervalo honesto contiene al ingenuo.
      contiene = (media - z * ee_b) <= (media - z * ee_i) &&
                 (media + z * ee_i) <= (media + z * ee_b),
      bloques_ensancha = ee_b > ee_i
    ),
    lectura = paste0(
      "Los dos intervalos se construyen alrededor de la misma cifra, la ",
      "media de los ", fino2(n), " municipios, sumándole y restándole el ",
      "error estándar de cada remuestreo multiplicado por el cuantil ",
      "normal: por eso comparten centro. Lo que cambia es la anchura, y ",
      "con ella lo que se puede afirmar. El intervalo de los municipios ",
      "sueltos va de ", tramo2(media + c(-1, 1) * z * ee_i), " y el de los ",
      "departamentos, de ", tramo2(media + c(-1, 1) * z * ee_b), ". Quedan ",
      "dos tramos a los que el segundo llega y el primero no: de ",
      tramo2(c(media - z * ee_b, media - z * ee_i)), " y de ",
      tramo2(c(media + z * ee_i, media + z * ee_b)), ". Para una cobertura ",
      "objetivo que caiga en uno de ellos, el método ingenuo declara una ",
      "diferencia significativa y el de bloques no la ve. Ése es el daño de ignorar la ",
      "dependencia espacial: no mueve la estimación, infla la CONFIANZA. ",
      "Para la media de la cobertura, los ", fino2(n), " municipios ",
      "informan como ", f5e2(n_eff2), " independientes.",
      # Una línea en blanco separa los párrafos: el ensamblador parte ahí.
      "\n\nLas réplicas, en cambio, no comparten centro. Las ",
      fino2(NB), " del remuestreo por departamentos promedian ",
      f5e2(mean(b_blq)), ", con un error de Monte Carlo de ", f5e2(emc_b),
      ": con tan pocas, buena parte de su distancia a la media de los ",
      "municipios es ruido, y con otra semilla puede cambiar de signo. Lo ",
      "que no es ruido es su esperanza. Calculada con ", fino2(NREP_ESP2),
      " réplicas, vale ", f5e2(esp2$media), ": ", f5e2(abs(desvio_esp2)),
      if (desvio_esp2 < 0) " por debajo" else " por encima",
      " de la media de los municipios, con un error de Monte Carlo de ",
      f5e2(esp2$emc), ". No es un fallo del montaje: los departamentos no ",
      "tienen el mismo número de municipios, así que cada réplica reúne ",
      "una cantidad distinta y su media es un cociente de dos sumas que ",
      "cambian a la vez. La esperanza de un cociente así no es la media ",
      "de partida. El módulo 4 mide ese desvío en la deserción.")
  )

  # -------------------------------------------------------------------
  # E3 · Cuántas estaciones hacen falta de verdad
  #
  # Invierte el n efectivo: en vez de preguntar cuánta información hay,
  # pregunta cuántas observaciones habría que tomar. Es la pregunta que
  # un estudiante se va a encontrar cuando diseñe un muestreo.
  #
  # EL HILO ES EL DEL MÓDULO 5, sobre otro dato. El tamaño efectivo sale
  # del cociente de dos remuestreos —estaciones sueltas frente a
  # departamentos enteros, el método del módulo 4 (`genera_cap1.R`, D.2)—
  # y la correlación media entre pares NO se mide: se despeja de esa
  # varianza con la identidad n_eff = n / (1 + (n - 1) rho).
  #
  # Hasta la ronda R1 este ejercicio pedía «estimar» esa correlación
  # promediando un correlograma por bandas cortado en 800 km, con pesos
  # estandarizados por filas. Ese promedio no es la correlación media, por
  # dos razones distintas que no hay que mezclar:
  #   · con todos los pares y EL MISMO PESO, el promedio centrado vale
  #     -1/(n-1) para cualquier dato (módulo 5): no mide nada;
  #   · con pesos estandarizados por filas el promedio ya no es -1/(n-1)
  #     —sale positivo—, pero pondera los pares de otra manera y la cifra
  #     depende de las bandas y del corte: cortando en 500 km ni 25
  #     independientes eran alcanzables, en 800 km sí 25 y no 50, y con
  #     todas las bandas hasta la distancia máxima también 50.
  # Las bandas salieron del cálculo; quedan solo en el apartado (c), como
  # la demostración de que la cifra depende de la elección.
  #
  # El dato es el archivo PÚBLICO del Taller 1, no `datos/procesado/`: un
  # ejercicio que el estudiante no puede ejecutar no es un ejercicio. Ese
  # archivo ya se repartió: aquí solo se lee.
  # -------------------------------------------------------------------
  message("  E3 · n efectivo, al revés")
  ARCHIVO_E3 <- "entrega/datos/taller1_estaciones.gpkg"
  est <- st_read(ARCHIVO_E3, quiet = TRUE)
  temp <- est$t_media_anual
  stopifnot(!anyNA(temp), !anyNA(est$departamento), !anyNA(est$altitud_m))
  n_est <- length(temp)
  # EL ORDEN DE LOS BLOQUES NO PUEDE DEPENDER DE LA REGIONAL. `split()`
  # sobre un vector de texto ordena los grupos con LC_COLLATE, y la misma
  # semilla elige entonces OTROS departamentos según la máquina: en es_ES
  # «Córdoba» va antes que «Cundinamarca» y en C va después. El orden
  # "radix" es el de los bytes y es el mismo en todas partes.
  dep_e3 <- factor(est$departamento,
                   levels = sort(unique(est$departamento), method = "radix"))
  n_dep <- nlevels(dep_e3)
  NB3 <- 4000L
  SEM_IID <- SEMILLA + 960L
  SEM_BLQ <- SEMILLA + 961L

  # Los dos remuestreos, escritos como función porque se repiten con
  # otras semillas, sin un departamento y sobre los residuos. Devuelve
  # los dos errores estándar.
  remuestrea_e3 <- function(y, dep, B, s_iid, s_blq) {
    bl <- split(y, droplevels(dep))
    set.seed(s_iid)
    b_i <- replicate(B, mean(sample(y, length(y), replace = TRUE)))
    set.seed(s_blq)
    b_b <- replicate(B, {
      e <- sample(seq_along(bl), length(bl), replace = TRUE)
      mean(unlist(bl[e], use.names = FALSE))
    })
    c(iid = sd(b_i), bloques = sd(b_b))
  }
  # Todo lo que el ejercicio deriva de esos dos errores estándar. La
  # correlación es la que CORRESPONDE a la varianza del remuestreo por
  # bloques; no es una medición aparte.
  deriva_e3 <- function(ee, n) {
    n_eff <- n * (ee[["iid"]] / ee[["bloques"]])^2
    rho <- (n / n_eff - 1) / (n - 1)
    list(n_eff = n_eff, rho = rho, techo = 1 / rho)
  }
  # Y al revés: para tener la precisión de `objetivo` observaciones
  # independientes CON ESA MISMA rho, ¿cuántas correlacionadas hacen falta?
  #   n_eff = n/(1+(n-1)rho)  =>  n = n_eff (1-rho) / (1 - n_eff rho)
  n_para <- function(objetivo, rho) {
    if (objetivo * rho >= 1) return(Inf)   # por encima del techo 1/rho
    objetivo * (1 - rho) / (1 - objetivo * rho)
  }

  ee3 <- remuestrea_e3(temp, dep_e3, NB3, SEM_IID, SEM_BLQ)
  d3 <- deriva_e3(ee3, n_est)
  # Con rho <= 0 no hay techo ni cuenta que hacer: el ejercicio entero
  # dejaría de tener sentido, y eso se dice aquí y no en la prosa.
  if (!(d3$n_eff < n_est) || !(d3$rho > 0))
    stop("E3: el remuestreo por bloques no ensancha (n_eff >= n o rho <= 0)")
  OBJETIVOS <- c(25L, 50L)
  para_25 <- n_para(OBJETIVOS[1], d3$rho)
  para_50 <- n_para(OBJETIVOS[2], d3$rho)
  # La lectura afirma que 25 se alcanza y 50 no. Si un dato o una semilla
  # nuevos lo cambian, hay que reescribirla, no publicarla.
  if (!is.finite(para_25) || is.finite(para_50))
    stop("E3: el techo ya no separa 25 de 50; la lectura hay que rehacerla")

  # --- (d) Lo mismo, descontando la altitud ----------------------------
  # La temperatura es casi toda altitud. Con la media del país como única
  # media, ese gradiente cuenta como parecido entre estaciones del mismo
  # departamento; con la altitud en la media, deja de contar. Mismas
  # semillas, para que el estudiante lo reproduzca.
  aj_alt <- lm(temp ~ est$altitud_m)
  res_alt <- unname(residuals(aj_alt))
  r2_alt <- summary(aj_alt)$r.squared
  ee_res <- remuestrea_e3(res_alt, dep_e3, NB3, SEM_IID, SEM_BLQ)
  d_res <- deriva_e3(ee_res, n_est)
  para_50_res <- n_para(OBJETIVOS[2], d_res$rho)
  # La lectura de (d) dice que con los residuos la correlación baja y que
  # 50 pasa a ser alcanzable. Si deja de ser así, se para.
  if (!(d_res$rho > 0 && d_res$rho < d3$rho) || !is.finite(para_50_res))
    stop("E3 (d): con los residuos la correlación no baja o 50 sigue fuera")

  # --- Cuánto de eso es la semilla -------------------------------------
  # El estudiante que lo haga en Python, o con otra semilla, no va a
  # obtener estas cifras: obtiene otras parecidas. Lo que tiene que
  # sostenerse es la conclusión, así que se repite el cálculo con otras
  # parejas de semillas, sobre la temperatura y sobre los residuos, y se
  # publica el rango.
  N_OTRAS <- 20L
  otras <- lapply(seq_len(N_OTRAS), function(k)
    deriva_e3(remuestrea_e3(temp, dep_e3, NB3,
                            SEMILLA + 1000L + k, SEMILLA + 1100L + k), n_est))
  otros_techos <- vapply(otras, function(o) o$techo, numeric(1))
  otros_neff <- vapply(otras, function(o) o$n_eff, numeric(1))
  if (!all(otros_techos > OBJETIVOS[1] & otros_techos < OBJETIVOS[2]))
    stop("E3: con alguna semilla el techo no queda entre 25 y 50")
  otras_res <- vapply(seq_len(N_OTRAS), function(k)
    deriva_e3(remuestrea_e3(res_alt, dep_e3, NB3,
                            SEMILLA + 1000L + k, SEMILLA + 1100L + k),
              n_est)$techo, numeric(1))
  if (!all(otras_res > OBJETIVOS[2]))
    stop("E3 (d): con alguna semilla el techo de los residuos no pasa de 50")

  # --- Cuánto de eso es el dato: un departamento menos -----------------
  # La semilla no es la única fuente de incertidumbre, ni la mayor. Se
  # quita un departamento cada vez y se rehace todo el cálculo.
  #
  # EL B DE AQUÍ SE RAZONA: tiene que ser el ruido el que no decida. Con
  # B = 4 000 el techo se mueve de una pareja de semillas a otra con la
  # desviación típica que se mide abajo (`sd(otros_techos)`, del orden de
  # una unidad). Con B = 20 000, cinco veces más, baja a menos de la
  # mitad. Se exige que cada techo quede a más de cuatro de esas
  # desviaciones del umbral de 50: si alguno queda más cerca, contar
  # cuántos lo pasan sería contar ruido, y se para.
  NB_JK <- 20000L
  SEM_JK_IID <- SEMILLA + 962L
  SEM_JK_BLQ <- SEMILLA + 963L
  jk <- lapply(levels(dep_e3), function(dpto) {
    queda <- dep_e3 != dpto
    d <- deriva_e3(remuestrea_e3(temp[queda], dep_e3[queda], NB_JK,
                                 SEM_JK_IID, SEM_JK_BLQ), sum(queda))
    list(departamento = dpto, estaciones = as.integer(sum(!queda)),
         techo = r10(d$techo))
  })
  jk_techo <- vapply(jk, function(j) j$techo, numeric(1))
  sd_semilla_jk <- sd(otros_techos) / sqrt(NB_JK / NB3)
  if (any(abs(jk_techo - OBJETIVOS[2]) < 4 * sd_semilla_jk))
    stop("E3: algún techo del jackknife queda a menos de 4 sd de 50; sube NB_JK")
  # El recorrido de arriba es la SENSIBILIDAD a un departamento, no la
  # incertidumbre del techo: los cálculos comparten casi todos sus
  # departamentos. El error estándar jackknife la repone, con los mismos
  # valores y sin remuestrear nada más.
  ee_jk_techo <- sqrt((n_dep - 1) / n_dep * sum((jk_techo - mean(jk_techo))^2))
  if (!(diff(range(jk_techo)) / 2 < ee_jk_techo))
    stop("E3: medio recorrido del jackknife ya no queda por debajo de su error estándar")
  jk_min <- jk[[which.min(jk_techo)]]
  jk_max <- jk[[which.max(jk_techo)]]
  jk_sobre <- sum(jk_techo > OBJETIVOS[2])
  # La lectura está escrita para lo que pasa: UN departamento voltea la
  # respuesta. Con cero o con varios hay que reescribirla.
  if (jk_sobre != 1L || !(jk_min$techo > OBJETIVOS[1]))
    stop("E3: el jackknife ya no deja un solo departamento sobre 50")

  # --- (c) Promediar un correlograma -----------------------------------
  # Con todos los pares y el mismo peso: el promedio centrado, calculado
  # de verdad sobre las 361 temperaturas y no escrito como -1/(n-1).
  zc <- temp - mean(temp)
  centrado <- ((sum(zc)^2 - sum(zc^2)) / (n_est * (n_est - 1))) / mean(zc^2)
  stopifnot(abs(centrado + 1 / (n_est - 1)) < 1e-9)
  # Con pesos estandarizados por filas —el estilo "W", el que `nb2listw`
  # pone si no se le dice otra cosa— la I de Moran de cada banda se
  # promedia ponderando por el número de pares de la banda. Las bandas
  # cubren TODOS los pares. Se hace a mano, con la matriz de distancias,
  # para que el auditor lo pueda rehacer sin spdep.
  stopifnot(identical(eval(formals(spdep::nb2listw)$style), "W"))
  dist_km <- as.matrix(dist(st_coordinates(est))) / 1000
  promedio_w <- function(ancho) {
    cortes <- seq(0, ceiling(max(dist_km) / ancho) * ancho, by = ancho)
    num <- 0; pares <- 0
    for (b in seq_len(length(cortes) - 1L)) {
      A <- (dist_km > cortes[b] & dist_km <= cortes[b + 1L]) * 1
      diag(A) <- 0
      card <- rowSums(A); con <- card > 0
      if (!any(con)) next
      W <- A[con, , drop = FALSE] / card[con]
      I_b <- (n_est / sum(con)) * sum(W * outer(zc[con], zc)) / sum(zc^2)
      num <- num + I_b * sum(A) / 2
      pares <- pares + sum(A) / 2
    }
    stopifnot(pares == n_est * (n_est - 1) / 2)
    num / pares
  }
  ANCHOS_W <- c(50L, 100L, 200L)
  prom_w <- vapply(ANCHOS_W, promedio_w, numeric(1))
  # La lectura dice que sale positivo y que cambia con el ancho.
  if (!all(prom_w > 0) || length(unique(sprintf("%.5f", prom_w))) != 3L)
    stop("E3 (c): el promedio con pesos W no es positivo o no cambia con las bandas")

  fino <- function(x) format(as.integer(x), big.mark = "\u202f")
  f5 <- function(x) sprintf("%.5f", x)
  menos <- function(x) sub("-", "\u2212", f5(x))

  E$e3 <- list(
    titulo = "Cuántas estaciones hacen falta de verdad",
    modulos = list(5L, 6L),
    enunciado = paste0(
      "Descarga `taller1_estaciones.gpkg`: las ", n_est, " estaciones del ",
      "IDEAM, con su temperatura media anual (columna `t_media_anual`), su ",
      "altitud (columna `altitud_m`) y su departamento (columna ",
      "`departamento`). (a) Calcula el error ",
      "estándar de la temperatura media de dos maneras, como en el módulo ",
      "4 y con ", fino(NB3), " réplicas cada una: remuestreando estaciones ",
      "sueltas (semilla ", SEM_IID, ") y remuestreando departamentos ",
      "enteros (semilla ", SEM_BLQ, "). Con el cociente de los dos, ¿a ",
      "cuántas estaciones independientes equivale la red, y con qué ",
      "fracción de la información se queda? (b) ¿Qué correlación media ",
      "entre pares corresponde a esa varianza? Si esa correlación se ",
      "mantuviera fija al cambiar el número de estaciones, ¿cuántas harían ",
      "falta para tener la precisión de ", OBJETIVOS[1], " independientes? ",
      "¿Y la de ", OBJETIVOS[2], "? (c) Sin calcular nada más: ¿de qué ",
      "depende que esa correlación se mantenga fija cuando se añaden ",
      "estaciones? ¿Y por qué no vale obtenerla promediando un ",
      "correlograma de las ", n_est, "? (d) Repite (a) y (b), con las ",
      "mismas semillas, sobre los residuos de la regresión lineal de la ",
      "temperatura sobre la altitud. ¿Qué cambia, y por qué?"),
    # Los rótulos son cortos a propósito: en el teléfono la tabla es tan
    # ancha como su rótulo más largo. Lo que cada cifra es lo dice la lectura.
    pasos = list(
      list(paso = "Estaciones", valor = as.integer(n_est)),
      list(paso = "Departamentos (bloques del remuestreo)",
           valor = as.integer(n_dep)),
      list(paso = "Temperatura media anual (°C)", valor = r10(mean(temp))),
      list(paso = "e.e. remuestreando estaciones", valor = r10(ee3[["iid"]])),
      list(paso = "e.e. remuestreando departamentos",
           valor = r10(ee3[["bloques"]])),
      list(paso = "(a) Tamaño efectivo de la red",
           valor = r10(d3$n_eff)),
      list(paso = "(a) Información que conserva (%)",
           valor = r10(100 * d3$n_eff / n_est)),
      list(paso = "(b) Correlación media entre pares",
           valor = r10(d3$rho)),
      list(paso = "(b) Techo con esa correlación fija",
           valor = r10(d3$techo)),
      list(paso = sprintf("(b) n que despeja la fórmula para %d",
                          OBJETIVOS[1]),
           valor = r10(para_25)),
      list(paso = sprintf("(b) Estaciones para la precisión de %d",
                          OBJETIVOS[1]),
           valor = as.integer(ceiling(para_25))),
      list(paso = sprintf("(b) Estaciones para la precisión de %d",
                          OBJETIVOS[2]),
           valor = "Ninguna: supera el techo"),
      list(paso = sprintf("(b) Techo sin %s", jk_min$departamento),
           valor = jk_min$techo),
      list(paso = sprintf("(b) Techo sin %s", jk_max$departamento),
           valor = jk_max$techo),
      list(paso = "(d) R² de la temperatura con la altitud",
           valor = r10(r2_alt)),
      list(paso = "(d) Tamaño efectivo, con los residuos",
           valor = r10(d_res$n_eff)),
      list(paso = "(d) Correlación media, con los residuos",
           valor = r10(d_res$rho)),
      list(paso = "(d) Techo, con los residuos",
           valor = r10(d_res$techo)),
      list(paso = sprintf("(d) Estaciones para la precisión de %d",
                          OBJETIVOS[2]),
           valor = as.integer(ceiling(para_50_res)))
    ),
    solucion = list(
      archivo = ARCHIVO_E3,
      n = as.integer(n_est),
      n_bloques = as.integer(n_dep),
      nboot = NB3,
      semilla_iid = SEM_IID, semilla_bloques = SEM_BLQ,
      media = r10(mean(temp)),
      ee_iid = r10(ee3[["iid"]]), ee_bloques = r10(ee3[["bloques"]]),
      factor = r10(ee3[["bloques"]] / ee3[["iid"]]),
      n_eff = r10(d3$n_eff),
      pct_informacion = r10(100 * d3$n_eff / n_est),
      # La correlación media que corresponde a la varianza del remuestreo
      # por bloques: (n/n_eff - 1)/(n - 1). Se despeja, no se mide.
      rho_medio = r10(d3$rho),
      # El techo SI esa correlación se mantiene fija al crecer n. Que se
      # mantenga depende de cómo se añadan las estaciones: apartado (c).
      techo = r10(d3$techo),
      objetivos = OBJETIVOS,
      n_para_25 = r10(para_25),
      estaciones_para_25 = as.integer(ceiling(para_25)),
      objetivo_25_alcanzable = is.finite(para_25),
      # 50 está por encima del techo. `Inf` no viaja a JSON, así que la
      # respuesta se publica como el booleano y no como null.
      objetivo_50_alcanzable = is.finite(para_50),
      otras_semillas = list(
        n = N_OTRAS,
        n_eff_min = r10(min(otros_neff)), n_eff_max = r10(max(otros_neff)),
        techo_min = r10(min(otros_techos)), techo_max = r10(max(otros_techos)),
        techo_sd = r10(sd(otros_techos)),
        residuos_techo_min = r10(min(otras_res)),
        residuos_techo_max = r10(max(otras_res))
      ),
      # Un departamento menos: lo que el dato, y no la semilla, mueve.
      jackknife = list(
        nboot = NB_JK,
        semilla_iid = SEM_JK_IID, semilla_bloques = SEM_JK_BLQ,
        por_departamento = jk,
        minimo = jk_min, maximo = jk_max,
        n_sobre_objetivo = as.integer(jk_sobre),
        ee_techo = r10(ee_jk_techo)
      ),
      # Apartado (c): lo que da promediar todos los pares, con este dato.
      centrado_todos_los_pares = r10(centrado),
      # Y con pesos estandarizados por filas, en bandas de tres anchos.
      pesos_filas = list(anchos_km = ANCHOS_W, promedio = r10(prom_w)),
      # Apartado (d): lo mismo sobre los residuos de temp ~ altitud.
      residuos = list(
        r2 = r10(r2_alt),
        ee_iid = r10(ee_res[["iid"]]), ee_bloques = r10(ee_res[["bloques"]]),
        n_eff = r10(d_res$n_eff),
        rho_medio = r10(d_res$rho),
        techo = r10(d_res$techo),
        caida_rho_pct = r10(100 * (1 - d_res$rho / d3$rho)),
        techo_sube = d_res$techo > d3$techo,
        n_para_25 = r10(n_para(OBJETIVOS[1], d_res$rho)),
        n_para_50 = r10(para_50_res),
        estaciones_para_50 = as.integer(ceiling(para_50_res)),
        objetivo_50_alcanzable = is.finite(para_50_res)
      )
    ),
    lectura = paste0(
      "(a) Los dos remuestreos dan errores estándar muy distintos: ",
      f5(ee3[["iid"]]), " °C con estaciones sueltas y ",
      f5(ee3[["bloques"]]), " °C con departamentos enteros, ",
      f5(ee3[["bloques"]] / ee3[["iid"]]), " veces más. Para la temperatura ",
      "media, las ", n_est, " estaciones informan como ", f5(d3$n_eff),
      " independientes: la red conserva el ", f5(100 * d3$n_eff / n_est),
      "\u00a0% de la información que aparenta.",
      # Una línea en blanco separa los párrafos: el ensamblador parte ahí.
      "\n\n(b) A esa varianza le corresponde una correlación media entre pares ",
      "de ", f5(d3$rho), ". No sale de medir correlaciones: se despeja de ",
      "la varianza que dio el remuestreo, y hereda las tres salvedades que ",
      "el módulo 5 pone a la cifra de Colombia. La primera tiene sentido ",
      "conocido: el remuestreo trata los ", n_dep, " departamentos como ",
      "bloques independientes entre sí, y si entre departamentos vecinos ",
      "queda dependencia positiva, subestima la varianza, esta correlación ",
      "se queda corta y el techo verdadero es menor. Si esa correlación se ",
      "mantuviera fija, el ",
      "tamaño efectivo no pasaría de ", f5(d3$techo), " por muchas ",
      "estaciones que se añadieran. La precisión de ", OBJETIVOS[1],
      " independientes pide ", f5(para_25), " estaciones, es decir, ",
      as.integer(ceiling(para_25)), "; la red actual, con ", n_est,
      ", ya la supera, porque informa como ", f5(d3$n_eff), ". La de ",
      OBJETIVOS[2], " queda por encima del techo: con esa correlación fija ",
      "no la alcanza ninguna red, por grande que sea.",
      "\n\nCuánto aguanta esa conclusión tiene dos respuestas. Frente a la ",
      "semilla, aguanta: con otras ", N_OTRAS, " parejas de semillas el ",
      "techo va de ", f5(min(otros_techos)), " a ", f5(max(otros_techos)),
      ", siempre entre ", OBJETIVOS[1], " y ", OBJETIVOS[2], ". Frente al ",
      "dato, no. Al quitar un departamento cada vez y repetir el cálculo, ",
      "con ", fino(NB_JK), " réplicas, el techo va de ", f5(jk_min$techo),
      " sin ", jk_min$departamento, " a ", f5(jk_max$techo), " sin ",
      jk_max$departamento, ", que tiene ", jk_max$estaciones, " de las ",
      n_est, " estaciones. Sin ", jk_max$departamento, " la precisión de ",
      OBJETIVOS[2], " pasa a ser alcanzable: un solo departamento de los ",
      n_dep, " voltea la respuesta. Ese recorrido es la sensibilidad a un ",
      "solo departamento, y se queda corto como medida de la incertidumbre: ",
      "los cálculos comparten casi todos sus departamentos. El error ",
      "estándar jackknife del techo, que el módulo 4 explica, es ",
      f5(ee_jk_techo), ". Es la incertidumbre heredada del ",
      "remuestreo, la de la primera salvedad del módulo 5, y aquí pesa ",
      "más que la semilla.",
      "\n\n(c) Que la correlación media se mantenga fija no es una propiedad ",
      "de la temperatura: depende de cómo se añadan las estaciones. Si las ",
      "nuevas se reparten como las actuales, las distancias entre pares se ",
      "siguen repartiendo igual, la correlación media apenas cambia y el ",
      "techo se sostiene. Si se ponen donde hoy hay pocas, como en la ",
      "Orinoquía o la Amazonía, la correlación media cambia aunque el ",
      "territorio sea el mismo. Y si la red se amplía a una región mayor, ",
      "entran pares cada vez más lejanos, la correlación media baja y el ",
      "tamaño efectivo sigue creciendo: ahí no hay techo. Es la tabla del ",
      "módulo 5 que compara rellenar con ampliar.",
      "\n\nEsa correlación tampoco se puede obtener promediando un ",
      "correlograma de las ", n_est, " estaciones. Con todos los pares y el ",
      "mismo peso para todos, el promedio centrado vale ",
      "\u22121/(n\u00a0\u2212\u00a01), aquí ", menos(centrado),
      ", con este dato y con cualquier otro. Con pesos estandarizados por ",
      "filas, que es lo que spdep pone si no se le pide otra cosa, el ",
      "promedio deja de ser ese y sale positivo: en bandas de ",
      ANCHOS_W[2], " km, ponderando cada banda por sus pares, da ",
      f5(prom_w[2]), ". Pero tampoco es la correlación media: esos pesos ",
      "ponderan los pares de otra manera, y la cifra depende de la ",
      "elección. Con bandas de ", ANCHOS_W[1], " km da ", f5(prom_w[1]),
      " y con bandas de ", ANCHOS_W[3], " km, ", f5(prom_w[3]), ".",
      "\n\n(d) La altitud sola explica casi toda la temperatura: el R² de ",
      "la regresión es ", f5(r2_alt), ". Con sus residuos, los mismos dos ",
      "remuestreos dan un tamaño efectivo de ", f5(d_res$n_eff),
      ", una correlación media de ", f5(d_res$rho), ", un ",
      f5(100 * (1 - d_res$rho / d3$rho)), "\u00a0% menor, y un techo de ",
      f5(d_res$techo), ". La precisión de ", OBJETIVOS[2],
      " independientes, que en (b) no alcanzaba ninguna red, pide ahora ",
      f5(para_50_res), " estaciones, es decir, ",
      as.integer(ceiling(para_50_res)), ". Con otras ", N_OTRAS,
      " parejas de semillas ese techo va de ", f5(min(otras_res)), " a ",
      f5(max(otras_res)), ", siempre por encima de ", OBJETIVOS[2],
      ". La red es la misma; lo que ha cambiado es qué se toma por media. ",
      "En (b) la media era una sola cifra para todo el país, y que las ",
      "estaciones de un mismo departamento estén a alturas parecidas ",
      "contaba como correlación entre ellas. Aquí la media cambia con la ",
      "altitud y ese parecido deja de contar. El techo depende, entonces, ",
      "también del modelo de la media: decidir qué parte del dato es media ",
      "y qué parte es dependencia es el problema de la estacionariedad, ",
      "el del módulo 6.")
  )

  # -------------------------------------------------------------------
  # E4 · ¿Cuál es «la» correlación?
  #
  # Tres escalas del mismo par de variables, y una pregunta que no tiene
  # respuesta única. Es la pincelada del MAUP con la que cierra el
  # capítulo, y remite al capítulo 3.
  # -------------------------------------------------------------------
  message("  E4 · Tres escalas, tres correlaciones")
  d <- st_drop_geometry(muni)
  d$dpto <- substr(d$divipola, 1, 2)
  ok <- !is.na(d$s11_punt_medio) & !is.na(d$s11_pct_internet)
  dd <- d[ok, ]

  # La escala intermedia se construye agrupando municipios por CERCANÍA,
  # no por división administrativa: así el ejercicio separa lo que es
  # efecto de la escala de lo que es efecto de la frontera concreta. El
  # punto de cada municipio es su punto interior (`st_point_on_surface`
  # del polígono completo), que el extracto ya trae como geometría.
  cen <- st_coordinates(st_geometry(muni[ok, ]))
  set.seed(SEMILLA + 950L)
  K_INTERMEDIA <- 150L
  grupos <- kmeans(cen, centers = K_INTERMEDIA, nstart = 25,
                   iter.max = 100)$cluster

  agr_por <- function(clave) {
    a <- tapply(dd$s11_punt_medio, clave, mean, na.rm = TRUE)
    b <- tapply(dd$s11_pct_internet, clave, mean, na.rm = TRUE)
    list(n = length(a), r = r10(cor(a, b, use = "complete.obs")))
  }
  esc_mun <- list(n = nrow(dd),
                  r = r10(cor(dd$s11_punt_medio, dd$s11_pct_internet)))
  esc_int <- agr_por(grupos)
  esc_dep <- agr_por(dd$dpto)

  # R5 · T5.2 (P-07): el r de los conglomerados depende del sorteo inicial de
  # k-medias. El enunciado fija la semilla, y aquí se mide cuánto se mueve
  # con otras: quien lo haga en Python, o con otra semilla, tiene que saber
  # dónde espera caer.
  SEM_KM <- SEMILLA + 950L
  NSTART_KM <- 25L
  ITER_KM <- 100L
  N_OTRAS_KM <- 20L
  r_otras_km <- vapply(seq_len(N_OTRAS_KM), function(k) {
    set.seed(SEM_KM + k)
    agr_por(kmeans(cen, centers = K_INTERMEDIA, nstart = NSTART_KM,
                   iter.max = ITER_KM)$cluster)$r
  }, numeric(1))
  # La lectura dice que con cualquiera de ellas el r queda entre los otros dos.
  if (!all(r_otras_km > esc_mun$r & r_otras_km < esc_dep$r))
    stop("E4: con alguna semilla el r de los conglomerados sale de entre el municipal y el departamental")
  if (!(esc_int$r >= min(r_otras_km) - 0.05 && esc_int$r <= max(r_otras_km) + 0.05))
    stop("E4: el r publicado queda lejos del recorrido de las otras semillas")

  # Ronda 3 (R-01): CUÁNTO DEL SALTO ES ESCALA Y CUÁNTO SON LAS FRONTERAS. Con
  # 150 conglomerados no se puede saber: para separar las dos cosas hacen
  # falta conglomerados por cercanía A LA ESCALA DE LOS DEPARTAMENTOS, tantos
  # como departamentos. La ronda 2 afirmaba que el salto «es de la escala y
  # no de las fronteras» sin haberlo medido, y medido no es así.
  K_DEP <- as.integer(esc_dep$n)
  SEM_KM33 <- SEMILLA + 951L
  set.seed(SEM_KM33)
  esc_33 <- agr_por(kmeans(cen, centers = K_DEP, nstart = NSTART_KM, iter.max = ITER_KM)$cluster)
  r_otras_33 <- vapply(seq_len(N_OTRAS_KM), function(k) {
    set.seed(SEM_KM33 + 100L * k)
    agr_por(kmeans(cen, centers = K_DEP, nstart = NSTART_KM, iter.max = ITER_KM)$cluster)$r
  }, numeric(1))
  # El reparto depende del sorteo —con la semilla del enunciado las fronteras
  # ponen más que la escala, y con la mayoría de las otras, menos—, así que se
  # da con la MEDIA de las 21 corridas y con su recorrido, no con una sola.
  r_33 <- c(esc_33$r, r_otras_33)
  por_escala <- mean(r_33) - esc_mun$r
  por_fronteras <- esc_dep$r - mean(r_33)
  # Lo que la lectura afirma: a la escala de los departamentos, por cercanía,
  # la correlación queda por encima de la de 150 grupos y por debajo de la
  # departamental, con cualquier semilla; y ni la escala ni las fronteras
  # ponen una parte despreciable, con ninguna.
  if (!all(r_33 > max(esc_int$r, esc_mun$r) & r_33 < esc_dep$r))
    stop("E4: con 33 conglomerados la correlación ya no queda entre la de 150 y la departamental")
  if (!(min(r_33) - esc_mun$r > 0.05 && esc_dep$r - max(r_33) > 0.05))
    stop("E4: con alguna semilla la escala o las fronteras ponen menos de 0.05 del salto; reescribe la lectura")

  E$e4 <- list(
    titulo = "¿Cuál es «la» correlación?",
    modulos = list(7L),
    enunciado = paste(
      "Toma el puntaje medio de Saber 11 y el porcentaje de hogares con",
      "internet, por municipio: son las columnas `s11_punt_medio` y",
      "`s11_pct_internet` de `cap1_municipios.gpkg`, el archivo del",
      "ejercicio 2. Calcula su correlación (a) por",
      "municipio, (b) agrupando los municipios en 150 conglomerados",
      "espaciales con k-medias sobre el punto interior de cada uno, que es",
      paste0("la geometría del archivo (semilla ", SEM_KM, ", ", NSTART_KM,
             " arranques y hasta ", ITER_KM, " iteraciones), y (c) por"),
      "departamento, con los dos primeros dígitos de `divipola`. La cifra",
      "de cada conglomerado y de cada departamento es la media sin",
      "ponderar de sus municipios. Escribe cuál de las tres es la",
      "correlación entre puntaje e internet en Colombia. (d) Repite (b) con",
      paste0("tantos conglomerados como departamentos, ", K_DEP, " (semilla ",
             SEM_KM33, "). Del salto que va de la cifra municipal a la"),
      "departamental, ¿cuánto pone la escala y cuánto pone por dónde pasan",
      "las fronteras de los departamentos?"),
    pasos = list(
      list(paso = "Municipios con las dos variables", valor = as.integer(esc_mun$n)),
      list(paso = "r por municipio", valor = esc_mun$r),
      list(paso = sprintf("r por conglomerado (%d grupos)", esc_int$n),
           valor = esc_int$r),
      list(paso = sprintf("r por conglomerado, menor de otras %d semillas", N_OTRAS_KM),
           valor = r10(min(r_otras_km))),
      list(paso = sprintf("r por conglomerado, mayor de otras %d semillas", N_OTRAS_KM),
           valor = r10(max(r_otras_km))),
      list(paso = sprintf("r por departamento (%d unidades)", esc_dep$n),
           valor = esc_dep$r),
      list(paso = sprintf("(d) r con %d conglomerados por cercanía", K_DEP), valor = esc_33$r),
      list(paso = sprintf("(d) Con otras %d semillas, el menor", N_OTRAS_KM),
           valor = r10(min(r_otras_33))),
      list(paso = sprintf("(d) Con otras %d semillas, el mayor", N_OTRAS_KM),
           valor = r10(max(r_otras_33))),
      list(paso = "(d) Media de las 21 corridas", valor = r10(mean(r_33))),
      list(paso = "(d) Del salto, la escala (con esa media)", valor = r10(por_escala)),
      list(paso = "(d) Del salto, las fronteras (con esa media)", valor = r10(por_fronteras))
    ),
    solucion = list(
      archivo = ARCHIVO_MUN,
      k_intermedia = K_INTERMEDIA,
      semilla_kmedias = SEM_KM, nstart = NSTART_KM, iter_max = ITER_KM,
      otras_semillas = list(n = N_OTRAS_KM, r_min = r10(min(r_otras_km)),
                            r_max = r10(max(r_otras_km))),
      ponderada = FALSE,
      # (d) por cercanía, a la escala de los departamentos (ronda 3)
      conglomerado_dep = esc_33, semilla_kmedias_dep = SEM_KM33,
      otras_semillas_dep = list(n = N_OTRAS_KM, r_min = r10(min(r_otras_33)),
                                r_max = r10(max(r_otras_33))),
      n_corridas_dep = as.integer(length(r_33)),
      r_media_dep = r10(mean(r_33)), r_min_dep = r10(min(r_33)), r_max_dep = r10(max(r_33)),
      salto = r10(esc_dep$r - esc_mun$r),
      salto_escala = r10(por_escala), salto_fronteras = r10(por_fronteras),
      salto_fronteras_min = r10(esc_dep$r - max(r_33)),
      salto_fronteras_max = r10(esc_dep$r - min(r_33)),
      queda_bajo_departamental = esc_33$r < esc_dep$r,
      municipal = esc_mun, conglomerado = esc_int, departamental = esc_dep,
      subida_mun_dep_pct = r10(100 * (esc_dep$r / esc_mun$r - 1)),
      # La correlación crece de forma monótona con el tamaño de la unidad
      monotona = esc_mun$r <= esc_int$r && esc_int$r <= esc_dep$r,
      respuesta = paste(
        "Ninguna de las tres, y las tres. La pregunta está mal planteada:",
        "«la correlación entre puntaje e internet en Colombia» no existe",
        "hasta que se dice sobre qué unidades se calcula. Las tres cifras",
        "son correctas y responden a tres preguntas distintas.")
    ),
    lectura = paste(
      "Éste es el problema de la unidad de área modificable (MAUP) en su",
      "forma más simple, el efecto ESCALA. El capítulo 3 añade el efecto",
      "ZONIFICACIÓN —misma escala, distinta partición— y la falacia",
      "ecológica, que es lo que pasa cuando la correlación entre",
      "agregados se lee como si fuera la correlación entre personas.",
      "Fíjate en que el enunciado agrupa por cercanía y no por",
      "departamento: los conglomerados cambian la escala sin usar ninguna",
      "frontera administrativa, y eso es lo que permite, en (d), separar",
      "una cosa de la otra.",
      paste0("\n\nLa cifra de los conglomerados no es única ni con la escala ",
             "fijada: k-medias empieza con un sorteo, y con otro sorteo salen ",
             "otros ", K_INTERMEDIA, " grupos. Con otras ", N_OTRAS_KM,
             " semillas la correlación va de ", sprintf("%.5f", min(r_otras_km)),
             " a ", sprintf("%.5f", max(r_otras_km)), ", siempre entre la ",
             "municipal y la departamental. Ese recorrido es el del k-medias ",
             "de R con ", NSTART_KM, " arranques; el de otro programa busca ",
             "los grupos de otra manera y puede salirse de él, y lo que se ",
             "mantiene es que cae entre las otras dos. Es el efecto de zonificación del ",
             "párrafo anterior, visto de cerca: misma escala, otra partición, ",
             "otra cifra. Y las tres correlaciones son de medias sin ponderar: ",
             "un municipio pequeño pesa en su grupo lo mismo que uno grande. ",
             "Ponderar por el número de estudiantes sería otra regla de ",
             "agregación, y el archivo no la permite porque no trae ese número.",
             "\n\n(d) Con ", K_DEP, " conglomerados por cercanía, tantos como ",
             "departamentos, la correlación es ", sprintf("%.5f", esc_33$r),
             ", y con otras ", N_OTRAS_KM, " semillas va de ",
             sprintf("%.5f", min(r_otras_33)), " a ", sprintf("%.5f", max(r_otras_33)),
             ": siempre por debajo de la departamental, que es ",
             sprintf("%.5f", esc_dep$r), ". A la misma escala, entonces, los ",
             "departamentos dan más correlación que unos grupos hechos solo por ",
             "cercanía. El salto que va de la cifra municipal a la departamental ",
             "es de ", sprintf("%.5f", esc_dep$r - esc_mun$r), ". Con la media de ",
             "las ", length(r_33), " corridas, ", sprintf("%.5f", mean(r_33)),
             ", la escala pone ", sprintf("%.5f", por_escala), " y por dónde ",
             "pasan las fronteras, ", sprintf("%.5f", por_fronteras), ". El ",
             "reparto se mueve con el sorteo: lo que ponen las fronteras va de ",
             sprintf("%.5f", esc_dep$r - max(r_33)), " a ",
             sprintf("%.5f", esc_dep$r - min(r_33)), " según la corrida. Lo que ",
             "no cambia es que ninguna de las dos partes es despreciable. Las ",
             "fronteras no son neutras: un departamento no es un trozo de mapa ",
             "cualquiera, y agrupa municipios que se parecen en algo más que ",
             "en estar cerca. Decir que la correlación sube «por la escala» es ",
             "decir solo una parte."))
  )

  # ===================================================================
  # R5 · T5.2 (P-18): cuatro ejercicios más, para los módulos que no tenían
  # práctica: el 2 (E5), el 3 (E6), el 8 y el 9 (E7) y el 10 (E8). Todos leen
  # solo `entrega/datos/`, y todos se calculan aquí con las mismas
  # operaciones que el estudiante ve en la solución. Los que no sortean nada
  # (E5, E7, E8) dan en Python las mismas cifras que en R.
  # ===================================================================

  # -------------------------------------------------------------------
  # E5 · Tres archivos de puntos, tres tipos de dato (módulo 2)
  #
  # El módulo 2 clasifica por «¿qué es aleatorio?» y avisa de que la clase
  # de la geometría no lo decide. Aquí se comprueba con tres archivos que
  # traen UN PUNTO POR FILA y son un patrón puntual, un dato geoestadístico
  # y un dato de área. La segunda mitad es el soporte, con el otro par de
  # columnas de Carolina del Norte (el módulo usa las de 1974).
  # -------------------------------------------------------------------
  message("  E5 · Tres archivos de puntos")
  ARCHIVO_PIN <- "entrega/datos/cap1_japanesepines.csv"
  ARCHIVO_NC <- "entrega/datos/cap1_nc.gpkg"
  pin5 <- read.csv(ARCHIVO_PIN)
  nc5 <- st_read(ARCHIVO_NC, quiet = TRUE)
  # Recién leído: a `muni` el ejercicio 2 le añadió la columna `dpto`.
  mun5 <- st_read(ARCHIVO_MUN, quiet = TRUE)
  # Columnas que no son la posición: ni `x`, ni `y`, ni la geometría.
  n_valor <- function(x) length(setdiff(names(st_drop_geometry_si(x)), c("x", "y")))
  st_drop_geometry_si <- function(x) if (inherits(x, "sf")) st_drop_geometry(x) else x
  clase_geom <- function(x) if (inherits(x, "sf")) as.character(unique(st_geometry_type(x))) else "ninguna"
  tres <- list(
    list(nombre = "Pinos", archivo = basename(ARCHIVO_PIN), filas = nrow(pin5), geometria = clase_geom(pin5),
         columnas_valor = n_valor(pin5), tipo = "patrón puntual"),
    list(nombre = "Estaciones", archivo = basename(ARCHIVO_E3), filas = nrow(est), geometria = clase_geom(est),
         columnas_valor = n_valor(est), tipo = "geoestadístico"),
    list(nombre = "Municipios", archivo = basename(ARCHIVO_MUN), filas = nrow(mun5), geometria = clase_geom(mun5),
         columnas_valor = n_valor(mun5), tipo = "de área"))
  # El argumento del ejercicio: el de pinos no trae NADA más que la posición,
  # y los otros dos traen la misma clase de geometría.
  if (tres[[1]]$columnas_valor != 0L || tres[[2]]$geometria != "POINT" ||
      tres[[3]]$geometria != "POINT" || tres[[2]]$columnas_valor < 1L)
    stop("E5: los tres archivos ya no son tres archivos de puntos como dice el enunciado")
  tasa5 <- 1000 * nc5$SID79 / nc5$BIR79
  tasa_media5 <- mean(tasa5)
  tasa_estado5 <- 1000 * sum(nc5$SID79) / sum(nc5$BIR79)
  stopifnot(abs(weighted.mean(tasa5, nc5$BIR79) - tasa_estado5) < 1e-9)
  cor_conteo5 <- cor(nc5$SID79, nc5$BIR79)
  cor_tasa5 <- cor(tasa5, nc5$BIR79)
  i_min5 <- which.min(nc5$BIR79); i_max5 <- which.max(nc5$BIR79)
  # Ronda 2 (V-04, V-05): lo que el módulo 2 dice y no calcula. El NIVEL de la
  # tasa no sigue al tamaño, pero su PRECISIÓN sí: en la mitad de condados
  # con menos nacimientos la tasa varía mucho más, y ahí están los ceros.
  chicos5 <- nc5$BIR79 <= median(nc5$BIR79)
  sd_chicos5 <- sd(tasa5[chicos5]); sd_grandes5 <- sd(tasa5[!chicos5])
  n_cero5 <- sum(tasa5 == 0); n_cero_chicos5 <- sum(tasa5 == 0 & chicos5)
  i_peor5 <- which.max(tasa5)
  # Ronda 3 (R-02): LA TASA MÁS ALTA NO ES DE UN CONDADO PEQUEÑO. Scotland
  # tiene el triple de las muertes esperadas con la tasa del estado: es un
  # exceso firme, y la ronda 2 lo ponía de ejemplo de tasa frágil. El ejemplo
  # de tasa frágil es la más alta del CUARTO de condados con menos
  # nacimientos, y los dos se contraponen: casi el mismo color en un mapa de
  # tasas, y lo contrario detrás. La probabilidad es la de Poisson de ver
  # tantas muertes o más con las esperadas a la tasa del estado.
  cuarto5 <- nc5$BIR79 <= quantile(nc5$BIR79, 0.25, names = FALSE)
  i_fragil5 <- which(cuarto5)[which.max(tasa5[cuarto5])]
  esperadas5 <- nc5$BIR79 * sum(nc5$SID79) / sum(nc5$BIR79)
  p_cola5 <- ppois(nc5$SID79 - 1, esperadas5, lower.tail = FALSE)
  puesto_fragil5 <- as.integer(rank(-tasa5, ties.method = "min")[i_fragil5])
  tasa_una_menos5 <- 1000 * (nc5$SID79[i_fragil5] - 1) / nc5$BIR79[i_fragil5]
  if (!(sd_chicos5 > 1.5 * sd_grandes5) || n_cero5 < 1L || n_cero_chicos5 != n_cero5)
    stop("E5: la tasa ya no varía más en los condados pequeños, o los ceros ya no están todos entre ",
         "ellos; reescribe la lectura")
  if (cuarto5[i_peor5] || !(p_cola5[i_peor5] < 0.001) ||
      !(nc5$SID79[i_peor5] > 2 * esperadas5[i_peor5]))
    stop("E5: la tasa más alta ya no es un exceso firme de un condado que no es de los pequeños")
  if (puesto_fragil5 != 2L || !(nc5$SID79[i_fragil5] <= 3) || !(p_cola5[i_fragil5] > 0.05) ||
      nc5$SID74[i_fragil5] != 0)
    stop("E5: el ejemplo de tasa frágil ya no es la segunda tasa más alta, con muy pocas muertes, ",
         "compatible con el azar y con cero muertes en la otra columna")
  # Lo que la lectura afirma: las dos tasas no coinciden, el conteo sigue al
  # tamaño y la tasa no.
  if (sprintf("%.5f", tasa_media5) == sprintf("%.5f", tasa_estado5) ||
      !(cor_conteo5 > 0.7) || !(abs(cor_tasa5) < 0.2))
    stop("E5: la media de las tasas y la tasa del estado coinciden, o las correlaciones ya no separan conteo de tasa")
  lado5 <- if (tasa_media5 > tasa_estado5) "por encima" else "por debajo"

  E$e5 <- list(
    titulo = "Tres archivos de puntos, tres tipos de dato",
    modulos = list(2L),
    enunciado = paste0(
      "Los archivos `", tres[[1]]$archivo, "`, `", tres[[2]]$archivo, "` y `",
      tres[[3]]$archivo, "` traen los tres un punto por fila. (a) Lee cada ",
      "uno y cuenta sus filas y las columnas que trae además de la posición. ",
      "Decide de qué tipo es cada dato con la pregunta del módulo 2: si se ",
      "volviera a tomar, ¿qué saldría distinto, las posiciones o los ",
      "valores? (b) El punto de cada municipio es un punto interior de su ",
      "polígono. ¿De qué trozo del municipio habla su columna `desercion`? ",
      "(c) El soporte, con `", basename(ARCHIVO_NC), "` y el par de columnas ",
      "que el módulo 2 no usó: calcula la tasa de muerte súbita por mil ",
      "nacidos de cada condado con `SID79` y `BIR79`, la media de las ",
      nrow(nc5), " tasas y la tasa del estado entero. ¿Por qué no coinciden, ",
      "y cuál de las dos contesta qué riesgo corre un bebé nacido en ",
      "Carolina del Norte? (d) Calcula la correlación de los nacimientos con ",
      "las muertes y con la tasa, y la desviación típica de la tasa en la ",
      "mitad de condados con menos nacimientos y en la otra mitad. ¿Cuál de ",
      "las dos cifras de un condado se puede sumar? Mira después los dos ",
      "condados con la tasa más alta: ¿cuántas muertes tiene cada uno, y ",
      "cuántas se esperarían con la tasa del estado? ¿De cuál de las dos ",
      "tasas te fías?"),
    # Los rótulos, cortos: en el teléfono la tabla es tan ancha como el más largo.
    pasos = c(
      lapply(tres, function(a) list(
        paso = sprintf("(a) %s: filas", a$nombre), valor = as.integer(a$filas))),
      lapply(tres, function(a) list(
        paso = sprintf("(a) %s: columnas además de la posición", a$nombre),
        valor = as.integer(a$columnas_valor))),
      lapply(tres, function(a) list(
        paso = sprintf("(a) %s: tipo de dato", a$nombre), valor = a$tipo)),
      list(
        list(paso = "(c) Muertes en el estado (SID79)", valor = as.integer(sum(nc5$SID79))),
        list(paso = "(c) Nacimientos en el estado (BIR79)", valor = as.integer(sum(nc5$BIR79))),
        list(paso = "(c) Media de las tasas (por mil)", valor = r10(tasa_media5)),
        list(paso = "(c) Tasa del estado (por mil)", valor = r10(tasa_estado5)),
        list(paso = "(d) Correlación de nacimientos con muertes", valor = r10(cor_conteo5)),
        list(paso = "(d) Correlación de nacimientos con la tasa", valor = r10(cor_tasa5)),
        list(paso = "(d) sd de la tasa, mitad con menos nacimientos", valor = r10(sd_chicos5)),
        list(paso = "(d) sd de la tasa, la otra mitad", valor = r10(sd_grandes5)),
        list(paso = "(d) Condados con tasa cero", valor = as.integer(n_cero5)),
        list(paso = "(d) De ellos, en la mitad con menos nacimientos",
             valor = as.integer(n_cero_chicos5)),
        list(paso = sprintf("(d) %s: muertes", nc5$NAME[i_peor5]), valor = as.integer(nc5$SID79[i_peor5])),
        list(paso = sprintf("(d) %s: muertes esperadas", nc5$NAME[i_peor5]), valor = r10(esperadas5[i_peor5])),
        list(paso = sprintf("(d) %s: muertes", nc5$NAME[i_fragil5]), valor = as.integer(nc5$SID79[i_fragil5])),
        list(paso = sprintf("(d) %s: muertes esperadas", nc5$NAME[i_fragil5]),
             valor = r10(esperadas5[i_fragil5])))),
    solucion = list(
      archivos = lapply(tres, function(a) file.path("entrega/datos", a$archivo)),
      archivo_nc = ARCHIVO_NC,
      tres = tres,
      nc = list(
        n = as.integer(nrow(nc5)),
        muertes = as.integer(sum(nc5$SID79)), nacimientos = as.integer(sum(nc5$BIR79)),
        tasa_media = r10(tasa_media5), tasa_estado = r10(tasa_estado5),
        diferencia = r10(tasa_media5 - tasa_estado5),
        media_sobre_estado = tasa_media5 > tasa_estado5,
        cor_conteo_nacimientos = r10(cor_conteo5),
        cor_tasa_nacimientos = r10(cor_tasa5),
        sd_tasa_mitad_menor = r10(sd_chicos5), sd_tasa_mitad_mayor = r10(sd_grandes5),
        n_tasa_cero = as.integer(n_cero5), n_tasa_cero_mitad_menor = as.integer(n_cero_chicos5),
        tasa_maxima = list(nombre = nc5$NAME[i_peor5], tasa = r10(tasa5[i_peor5]),
                           nacimientos = as.integer(nc5$BIR79[i_peor5]),
                           muertes = as.integer(nc5$SID79[i_peor5]),
                           esperadas = r10(esperadas5[i_peor5]),
                           p_poisson = r10(p_cola5[i_peor5]),
                           en_cuarto_menor = cuarto5[i_peor5]),
        tasa_fragil = list(nombre = nc5$NAME[i_fragil5], tasa = r10(tasa5[i_fragil5]),
                           nacimientos = as.integer(nc5$BIR79[i_fragil5]),
                           muertes = as.integer(nc5$SID79[i_fragil5]),
                           esperadas = r10(esperadas5[i_fragil5]),
                           p_poisson = r10(p_cola5[i_fragil5]),
                           puesto = puesto_fragil5,
                           tasa_con_una_menos = r10(tasa_una_menos5),
                           muertes_otra_columna = as.integer(nc5$SID74[i_fragil5]),
                           en_cuarto_menor = cuarto5[i_fragil5]),
        condado_menor = list(nombre = nc5$NAME[i_min5], nacimientos = as.integer(nc5$BIR79[i_min5])),
        condado_mayor = list(nombre = nc5$NAME[i_max5], nacimientos = as.integer(nc5$BIR79[i_max5])))
    ),
    lectura = paste0(
      "(a) Los tres archivos traen un punto por fila y son tres tipos de ",
      "dato distintos. El de los ", tres[[1]]$filas, " pinos no trae nada ",
      "más que la posición: la posición es el dato, y es lo que saldría ",
      "distinto en otro bosque igual. Es un patrón puntual. El de las ",
      tres[[2]]$filas, " estaciones trae posición y medida. La posición la ",
      "decidió quien montó la red, y lo que saldría distinto es la ",
      "temperatura, que existe también donde no hay estación: es un dato ",
      "geoestadístico. El de los ", fino(tres[[3]]$filas), " municipios ",
      "también trae un punto y unas medidas, pero ese punto no es ni el dato ",
      "ni el sitio de la medida: es una marca dentro de un polígono que no ",
      "se mueve. Es un dato de área. La clase de la geometría no decide el ",
      "tipo. Lo decide qué es aleatorio.",
      "\n\n(b) La deserción de un municipio habla del municipio entero, de ",
      "todos sus estudiantes, y no del punto que lo representa en el ",
      "archivo. Tratar esos puntos como un patrón puntual sería estudiar ",
      "dónde cae el punto interior de cada polígono, que depende del trazado ",
      "de los límites y de nada más.",
      "\n\n(c) La media de las ", nrow(nc5), " tasas es ", f5(tasa_media5),
      " por mil y la tasa del estado, ", f5(tasa_estado5), ": la primera ",
      "queda ", lado5, ". No coinciden porque la media de las tasas da el ",
      "mismo peso a cada condado, al de ", fino(nc5$BIR79[i_min5]),
      " nacimientos (", nc5$NAME[i_min5], ") igual que al de ",
      fino(nc5$BIR79[i_max5]), " (", nc5$NAME[i_max5], "). La tasa del ",
      "estado reparte ", fino(sum(nc5$SID79)), " muertes entre ",
      fino(sum(nc5$BIR79)), " nacimientos, y cada nacimiento cuenta una vez: ",
      "es la media de las tasas ponderada por los nacimientos. El riesgo de ",
      "un bebé nacido en el estado lo contesta esa. La media sin ponderar ",
      "contesta otra pregunta, la de la tasa de un condado típico.",
      "\n\n(d) Las muertes son un conteo: las del estado son la suma de las ",
      "de sus condados, y por eso crecen con los nacimientos (correlación ",
      f5(cor_conteo5), "). Esa es la cifra que se puede sumar. La tasa no ",
      "se suma, y su nivel no sigue al tamaño (", menos(cor_tasa5), "). Su ",
      "precisión sí, que es el aviso del módulo 2: en la mitad de condados ",
      "con menos nacimientos la desviación típica de la tasa es ",
      f5(sd_chicos5), ", y en la otra mitad, ", f5(sd_grandes5), ". Los ",
      n_cero5, " condados con tasa cero están todos en la primera mitad: ",
      "con pocos nacimientos, una muerte de más o de menos mueve mucho la tasa.",
      "\n\nPero el tamaño hay que mirarlo condado a condado, y las dos tasas ",
      "más altas lo enseñan. La mayor es la de ", nc5$NAME[i_peor5], ", ",
      f5(tasa5[i_peor5]), " por mil, y no es frágil: son ", nc5$SID79[i_peor5],
      " muertes sobre ", fino(nc5$BIR79[i_peor5]), " nacimientos, donde con ",
      "la tasa del estado se esperaban ", f5(esperadas5[i_peor5]), ". Si las ",
      "muertes fueran de Poisson con esa media, ver tantas o más tendría una ",
      "probabilidad de ", f5(p_cola5[i_peor5]), ". La segunda es la de ",
      nc5$NAME[i_fragil5], ", ", f5(tasa5[i_fragil5]), ": ", nc5$SID79[i_fragil5],
      " muertes sobre ", nc5$BIR79[i_fragil5], " nacimientos, donde se ",
      "esperaban ", f5(esperadas5[i_fragil5]), ", y la misma probabilidad es ",
      f5(p_cola5[i_fragil5]), ". Con una muerte menos su tasa sería ",
      f5(tasa_una_menos5), ", y en la columna SID74, la del módulo 2, tiene ",
      nc5$SID74[i_fragil5], ". Un mapa de tasas pinta a los dos condados casi ",
      "del mismo color. La tasa sola no distingue un exceso firme de uno que ",
      "depende de una muerte: hay que mirar con ella el denominador.")
  )

  # -------------------------------------------------------------------
  # E6 · Tobler con los cinco vecinos más próximos (módulo 3)
  #
  # El módulo 3 mide la dependencia por bandas de distancia, con su control
  # por permutación y descontando la altitud. Aquí se repiten las tres cosas
  # con OTRA vecindad —los cinco vecinos más próximos, pesos estandarizados
  # por filas— y a mano, con la matriz de distancias, para que ninguna cifra
  # se pueda copiar del módulo y para que se vea de qué está hecha la I.
  # -------------------------------------------------------------------
  message("  E6 · Tobler con cinco vecinos")
  K6 <- 5L
  xy6 <- st_coordinates(est)
  stopifnot(!any(duplicated(xy6)))
  D6 <- as.matrix(dist(xy6)) / 1000
  ord6 <- t(apply(D6, 1, order))
  # Sin empates en la frontera del quinto vecino: la vecindad es única.
  stopifnot(all(D6[cbind(seq_len(n_est), ord6[, K6 + 1L])] <
                D6[cbind(seq_len(n_est), ord6[, K6 + 2L])]))
  vec6 <- ord6[, 2:(K6 + 1L)]
  moran6 <- function(y) {
    z <- y - mean(y)
    sum(z * rowMeans(matrix(z[vec6], ncol = K6))) / sum(z^2)
  }
  alt6 <- est$altitud_m
  I_temp <- moran6(temp); I_alt <- moran6(alt6); I_res <- moran6(res_alt)
  # Contraste con spdep, que es quien lo calcula en el resto del curso.
  lw6 <- nb2listw(knn2nb(knearneigh(xy6, k = K6)), style = "W")
  stopifnot(abs(moran.test(temp, lw6)$estimate[["Moran I statistic"]] - I_temp) < 1e-9)
  NPERM6 <- 9999L
  SEM_PERM6 <- SEMILLA + 980L
  set.seed(SEM_PERM6)
  perm_temp <- replicate(NPERM6, moran6(sample(temp)))
  perm_res <- replicate(NPERM6, moran6(sample(res_alt)))
  n_ge_temp <- sum(perm_temp >= I_temp); n_ge_res <- sum(perm_res >= I_res)
  caida6 <- 100 * (1 - I_res / I_temp)
  d5 <- D6[cbind(seq_len(n_est), ord6[, K6 + 1L])]
  # Ronda 2 (V-06): la I va dividida por la varianza de cada variable, así
  # que su caída mide el parecido EN PROPORCIÓN a lo que varía cada una. En
  # términos absolutos —el producto medio de cada valor centrado por el
  # promedio de sus vecinas— lo que queda es mucho menos.
  autocov6 <- function(y) { z <- y - mean(y); mean(z * rowMeans(matrix(z[vec6], ncol = K6))) }
  ac_temp <- autocov6(temp); ac_res <- autocov6(res_alt)
  if (!(100 * ac_res / ac_temp < 10))
    stop("E6: la autocovarianza de los residuos ya no es una parte pequeña de la de la temperatura")
  # Lo que la lectura afirma.
  if (n_ge_temp != 0L || n_ge_res != 0L)
    stop("E6: alguna permutación alcanza la I observada; reescribe la lectura")
  if (!(I_alt > I_temp && I_temp > I_res && I_res > max(perm_res)))
    stop("E6: el orden altitud > temperatura > residuos > permutaciones ya no se cumple")
  if (!(abs(mean(perm_temp) + 1 / (n_est - 1)) < 4 * sd(perm_temp) / sqrt(NPERM6)))
    stop("E6: la media de las permutaciones no es compatible con -1/(n-1)")

  E$e6 <- list(
    titulo = "Tobler con los cinco vecinos más próximos",
    modulos = list(3L),
    enunciado = paste0(
      "Con `", basename(ARCHIVO_E3), "`, toma como vecinas de cada estación ",
      "las ", K6, " más próximas. (a) Calcula la I de Moran de la ",
      "temperatura (`t_media_anual`) con esa vecindad y pesos estandarizados ",
      "por filas, a mano: centra la variable, promedia para cada estación ",
      "los valores centrados de sus ", K6, " vecinas, y divide la suma de ",
      "los productos de cada valor por ese promedio entre la suma de los ",
      "cuadrados. (b) El control: permuta las temperaturas entre las ",
      "estaciones ", fino(NPERM6), " veces (semilla ", SEM_PERM6, ") y ",
      "recalcula la I cada vez. ¿Dónde queda la observada? (c) Repite (a) ",
      "con la altitud (`altitud_m`) y con los residuos de la regresión ",
      "lineal de la temperatura sobre la altitud. ¿Qué parte de la ",
      "dependencia de la temperatura es la de la altitud, y qué queda?"),
    pasos = list(
      list(paso = "Estaciones", valor = as.integer(n_est)),
      list(paso = "Distancia mediana a la quinta vecina (km)", valor = r10(median(d5))),
      list(paso = "Distancia máxima a la quinta vecina (km)", valor = r10(max(d5))),
      list(paso = "(a) I de Moran de la temperatura", valor = r10(I_temp)),
      list(paso = "(b) Media de la I en las permutaciones", valor = r10(mean(perm_temp))),
      list(paso = "(b) Mayor I de las permutaciones", valor = r10(max(perm_temp))),
      list(paso = "(b) Permutaciones que alcanzan la observada", valor = as.integer(n_ge_temp)),
      list(paso = "(b) Valor p (cota)", valor = r10(1 / (NPERM6 + 1))),
      list(paso = "(c) I de Moran de la altitud", valor = r10(I_alt)),
      list(paso = "(c) I de Moran de los residuos", valor = r10(I_res)),
      list(paso = "(c) Caída de la I al descontar la altitud (%)", valor = r10(caida6)),
      list(paso = "(c) Mayor I de los residuos permutados", valor = r10(max(perm_res))),
      list(paso = "(c) Producto medio con las vecinas, temperatura", valor = r10(ac_temp)),
      list(paso = "(c) Producto medio con las vecinas, residuos", valor = r10(ac_res)),
      list(paso = "(c) Lo que queda de ese producto (%)", valor = r10(100 * ac_res / ac_temp))
    ),
    solucion = list(
      archivo = ARCHIVO_E3, n = as.integer(n_est), k = K6,
      d5_mediana_km = r10(median(d5)), d5_max_km = r10(max(d5)),
      I_temperatura = r10(I_temp), I_altitud = r10(I_alt), I_residuos = r10(I_res),
      r2_altitud = r10(r2_alt),
      caida_pct = r10(caida6),
      autocov_temperatura = r10(ac_temp), autocov_residuos = r10(ac_res),
      autocov_queda_pct = r10(100 * ac_res / ac_temp),
      permutacion = list(
        nperm = NPERM6, semilla = SEM_PERM6,
        esperanza = r10(-1 / (n_est - 1)),
        media = r10(mean(perm_temp)), sd = r10(sd(perm_temp)),
        min = r10(min(perm_temp)), max = r10(max(perm_temp)),
        n_mayor_o_igual = as.integer(n_ge_temp),
        ninguna_alcanza = n_ge_temp == 0L,
        residuos_ninguna_alcanza = n_ge_res == 0L,
        p_cota = r10(1 / (NPERM6 + 1)),
        residuos_max = r10(max(perm_res)),
        residuos_n_mayor_o_igual = as.integer(n_ge_res))
    ),
    lectura = paste0(
      "(a) Con las ", K6, " vecinas más próximas, la I de Moran de la ",
      "temperatura es ", f5(I_temp), ". Con pesos estandarizados por filas, ",
      "la I es la pendiente de la recta que ajusta el promedio de las ",
      "vecinas sobre el valor de la estación, los dos centrados: una ",
      "estación un grado por encima de la media tiene vecinas que, en ",
      "promedio, están ", f5(I_temp), " grados por encima. La vecindad no es de una distancia ",
      "fija: la quinta vecina está a ", f5(median(d5)), " km en la estación ",
      "mediana y a ", f5(max(d5)), " km en la más aislada.",
      "\n\n(b) Permutadas, las temperaturas dan una I que va de ",
      menos(min(perm_temp)), " a ", f5(max(perm_temp)), ", con media ",
      menos(mean(perm_temp)), ": ninguna de las ", fino(NPERM6),
      " permutaciones alcanza la observada, y el valor p es, como ",
      "mucho, ", f5(1 / (NPERM6 + 1)), ". Las estaciones son las mismas y ",
      "están en el mismo sitio. Lo que la permutación rompe es qué ",
      "temperatura va en cada una, y con eso basta para que la I se quede ",
      "en torno a cero.",
      "\n\n(c) La altitud está todavía más autocorrelacionada que la ",
      "temperatura: su I es ", f5(I_alt), ". Y la temperatura es casi toda ",
      "altitud (el R² de la regresión es ", f5(r2_alt), "), así que parte ",
      "de su parecido entre vecinas es heredado: las estaciones vecinas ",
      "están a alturas parecidas. Con los residuos la I baja a ", f5(I_res),
      ", un ", f5(caida6), "\u00a0% menos. «Qué parte» tiene dos ",
      "respuestas, y hay que decir cuál se da. La I mide el parecido entre ",
      "vecinas en proporción a lo que varía cada variable, y en esa medida ",
      "la altitud se lleva un ", f5(caida6), "\u00a0%. Pero los residuos ",
      "varían mucho menos que la temperatura. Sin dividir por la varianza, ",
      "el producto medio de cada valor centrado por el promedio de sus ",
      "vecinas pasa de ", f5(ac_temp), " a ", f5(ac_res), ": queda el ",
      f5(100 * ac_res / ac_temp), "\u00a0%. Las dos cifras salen de esta ",
      "vecindad y de una recta, y dicen cosas distintas: casi todo lo que ",
      "las vecinas comparten en grados es altitud, y lo poco que queda sigue ",
      "ordenado en el espacio. No es ruido: la mayor I de los residuos ",
      "permutados es ", f5(max(perm_res)), ".")
  )

  # -------------------------------------------------------------------
  # E7 · Lo que pesa una geometría (módulos 8 y 9)
  #
  # El módulo 9 mide lo que cuesta cada clase de `sf` en memoria, con un
  # punto. Aquí se mide en disco y con polígonos de verdad: 33 filas pesan
  # veinte veces más que 1 122, y la diferencia son los vértices. El
  # apartado (d) es el módulo 8: qué paquete para qué pregunta.
  # -------------------------------------------------------------------
  message("  E7 · Lo que pesa una geometría")
  ARCHIVO_DEP <- "entrega/datos/taller1_departamentos.gpkg"
  dep7 <- st_read(ARCHIVO_DEP, quiet = TRUE)
  stopifnot(all(st_geometry_type(dep7) == "MULTIPOLYGON"))
  partes7 <- lengths(st_geometry(dep7))
  vert7 <- vapply(st_geometry(dep7), function(g) nrow(st_coordinates(g)), numeric(1))
  bytes_dep <- file.size(ARCHIVO_DEP); bytes_mun <- file.size(ARCHIVO_MUN)
  # Lo que ocupa UNA coordenada escrita en doble precisión, medido.
  BYTES_COORD <- length(writeBin(1, raw()))
  i_partes <- which.max(partes7); i_vmax <- which.max(vert7); i_vmin <- which.min(vert7)
  bytes_por_vertice <- bytes_dep / sum(vert7)
  # Ronda 2 (V-08): un GeoPackage tiene un peso fijo aunque no lleve ninguna
  # fila. Se mide escribiendo la capa vacía, y se descuenta.
  f_vacio <- tempfile(fileext = ".gpkg")
  st_write(muni[0, ], f_vacio, quiet = TRUE)
  bytes_vacio <- file.size(f_vacio); unlink(f_vacio)
  f_vacio_d <- tempfile(fileext = ".gpkg")
  st_write(dep7[0, ], f_vacio_d, quiet = TRUE)
  stopifnot(file.size(f_vacio_d) == bytes_vacio); unlink(f_vacio_d)
  neto_vertice <- (bytes_dep - bytes_vacio) / sum(vert7)
  neto_fila_mun <- (bytes_mun - bytes_vacio) / nrow(muni)
  if (!(bytes_vacio > 0.2 * bytes_mun && bytes_vacio < 0.05 * bytes_dep) ||
      !(neto_vertice > 2 * BYTES_COORD && neto_vertice < bytes_por_vertice))
    stop("E7: el peso fijo del contenedor ya no pesa mucho en el archivo pequeño y poco en el grande")
  # Lo que la lectura afirma: menos filas y mucho más peso; y el peso por
  # vértice es el de dos coordenadas, con poco más.
  if (!(nrow(dep7) < nrow(muni) && bytes_dep > 10 * bytes_mun))
    stop("E7: el archivo de departamentos ya no pesa mucho más que el de municipios")
  if (!(bytes_por_vertice > 2 * BYTES_COORD && bytes_por_vertice < 2.2 * BYTES_COORD))
    stop("E7: los bytes por vértice ya no son los de dos coordenadas")
  if (sum(partes7 == max(partes7)) != 1L)
    stop("E7: hay empate en el departamento con más partes")

  E$e7 <- list(
    titulo = "Lo que pesa una geometría",
    modulos = list(8L, 9L),
    enunciado = paste0(
      "Compara `", basename(ARCHIVO_DEP), "`, los ", nrow(dep7),
      " departamentos con su polígono, y `", basename(ARCHIVO_MUN), "`, los ",
      fino(nrow(muni)), " municipios con un punto cada uno. (a) ¿Cuánto pesa ",
      "cada archivo en disco, y cuánto por fila? (b) En los departamentos, ",
      "cuenta las partes de cada geometría: ¿cuántos tienen más de una, y ",
      "cuál tiene más? (c) Cuenta los vértices de cada departamento y los de ",
      "todos. ¿Cuántos bytes del archivo tocan por vértice, y qué te dice esa ",
      "cifra de lo que el archivo guarda? (d) Con la tabla del módulo 8: ",
      "¿qué paquete usarías para leer estos dos archivos, cuál para decidir ",
      "qué departamentos son vecinos, cuál para estudiar si los pinos del ",
      "ejercicio 5 están agrupados y cuál para interpolar la temperatura ",
      "entre las estaciones?"),
    pasos = list(
      list(paso = "(a) Departamentos: filas", valor = as.integer(nrow(dep7))),
      list(paso = "(a) Departamentos: bytes en disco", valor = as.integer(bytes_dep)),
      list(paso = "(a) Departamentos: bytes por fila, redondeados",
           valor = as.integer(round(bytes_dep / nrow(dep7)))),
      list(paso = "(a) Municipios: filas", valor = as.integer(nrow(muni))),
      list(paso = "(a) Municipios: bytes en disco", valor = as.integer(bytes_mun)),
      list(paso = "(a) Municipios: bytes por fila, redondeados",
           valor = as.integer(round(bytes_mun / nrow(muni)))),
      list(paso = "(b) Departamentos con más de una parte", valor = as.integer(sum(partes7 > 1))),
      list(paso = sprintf("(b) Más partes: %s", dep7$shapeName[i_partes]),
           valor = as.integer(partes7[i_partes])),
      list(paso = "(c) Vértices de los departamentos", valor = as.integer(sum(vert7))),
      list(paso = sprintf("(c) Más vértices: %s", dep7$shapeName[i_vmax]),
           valor = as.integer(vert7[i_vmax])),
      list(paso = sprintf("(c) Menos vértices: %s", dep7$shapeName[i_vmin]),
           valor = as.integer(vert7[i_vmin])),
      list(paso = "(c) Bytes del archivo por vértice", valor = r10(bytes_por_vertice)),
      list(paso = "(c) Bytes de dos coordenadas (doble precisión)",
           valor = as.integer(2L * BYTES_COORD)),
      list(paso = "(c) Bytes de un GeoPackage sin filas", valor = as.integer(bytes_vacio)),
      list(paso = "(c) Bytes por vértice, sin ese peso fijo", valor = r10(neto_vertice))
    ),
    solucion = list(
      archivo = ARCHIVO_DEP, archivo_municipios = ARCHIVO_MUN,
      departamentos = list(
        filas = as.integer(nrow(dep7)), bytes = as.integer(bytes_dep),
        bytes_por_fila = as.integer(round(bytes_dep / nrow(dep7))),
        geometria = as.character(unique(st_geometry_type(dep7))),
        n_con_varias_partes = as.integer(sum(partes7 > 1)),
        mas_partes = list(nombre = dep7$shapeName[i_partes], partes = as.integer(partes7[i_partes])),
        vertices = as.integer(sum(vert7)),
        mas_vertices = list(nombre = dep7$shapeName[i_vmax], vertices = as.integer(vert7[i_vmax])),
        menos_vertices = list(nombre = dep7$shapeName[i_vmin], vertices = as.integer(vert7[i_vmin])),
        bytes_por_vertice = r10(bytes_por_vertice)),
      municipios = list(
        filas = as.integer(nrow(muni)), bytes = as.integer(bytes_mun),
        bytes_por_fila = as.integer(round(bytes_mun / nrow(muni))),
        geometria = as.character(unique(st_geometry_type(muni)))),
      razon_bytes = r10(bytes_dep / bytes_mun),
      bytes_vacio = as.integer(bytes_vacio),
      pct_vacio_municipios = r10(100 * bytes_vacio / bytes_mun),
      bytes_por_vertice_neto = r10(neto_vertice),
      bytes_por_fila_municipios_neto = as.integer(round(neto_fila_mun)),
      bytes_coordenada = as.integer(BYTES_COORD),
      bytes_dos_coordenadas = as.integer(2L * BYTES_COORD),
      # (d) el paquete de cada pregunta, con los nombres de la tabla del módulo 8
      paquetes = list(leer = "sf", vecindad = "spdep", patron = "spatstat",
                      interpolar = "gstat")
    ),
    lectura = paste0(
      "(a) El archivo de los ", nrow(dep7), " departamentos pesa ",
      fino(bytes_dep), " bytes y el de los ", fino(nrow(muni)),
      " municipios, ", fino(bytes_mun), ": ", f5(bytes_dep / bytes_mun),
      " veces más peso, con ", nrow(dep7), " filas frente a ",
      fino(nrow(muni)), ". Por fila son unos ",
      fino(round(bytes_dep / nrow(dep7))), " bytes frente a unos ",
      fino(round(bytes_mun / nrow(muni))), ". Los atributos no lo explican, porque ",
      "son unas pocas columnas en los dos. Lo explica la geometría.",
      "\n\n(b) Los ", nrow(dep7), " departamentos son multipolígonos, y ",
      sum(partes7 > 1), " tienen más de una parte, es decir, trozos que ",
      "no se tocan, como una isla. El que más tiene es ", dep7$shapeName[i_partes],
      ", con ", partes7[i_partes], ". Un punto no tiene nada de esto: es un ",
      "par de coordenadas.",
      "\n\n(c) Entre todos suman ", fino(sum(vert7)), " vértices, de los ",
      fino(vert7[i_vmin]), " de ", dep7$shapeName[i_vmin], " a los ",
      fino(vert7[i_vmax]), " de ", dep7$shapeName[i_vmax], ". Al archivo le ",
      "tocan ", f5(bytes_por_vertice), " bytes por vértice, y dos ",
      "coordenadas en doble precisión ocupan ", 2L * BYTES_COORD, ": el ",
      "archivo es, casi entero, la lista de vértices. La cuenta por fila de ",
      "(a) tiene una trampa que en esta casi no cuenta: un GeoPackage ocupa ",
      fino(bytes_vacio), " bytes aunque no lleve ninguna fila. En el archivo ",
      "de los municipios eso es el ", f5(100 * bytes_vacio / bytes_mun),
      "\u00a0% del peso, y descontado quedan unos ", fino(round(neto_fila_mun)),
      " bytes por municipio; en el de los departamentos apenas se nota, y ",
      "los bytes por vértice pasan a ", f5(neto_vertice), ". Por eso el detalle del ",
      "trazado es lo que cuesta, y no el número de filas, y por eso el ",
      "archivo de municipios del capítulo viaja con un punto y no con su ",
      "polígono.",
      "\n\n(d) Leer los dos archivos, contar partes y vértices: sf. Decidir ",
      "qué departamentos son vecinos y construir sus pesos: spdep, que ",
      "trabaja sobre lo que sf ha leído. Estudiar si los pinos están ",
      "agrupados: spatstat, que tiene su propio objeto para un patrón ",
      "puntual. Interpolar la temperatura entre estaciones: gstat. Son las ",
      "tres ramas del módulo 2, cada una con su paquete, y sf debajo de dos ",
      "de ellas.")
  )

  # -------------------------------------------------------------------
  # E8 · Validar según la pregunta (módulo 10)
  #
  # El módulo 10 compara diez pliegues al azar con diez bloques espaciales.
  # Aquí la comparación es entre dejar fuera UNA estación y dejar fuera su
  # DEPARTAMENTO entero, que no sortea nada: las cifras salen iguales en R
  # y en Python. Y se añaden dos predictores que no usan vecinas —la media
  # de las demás y la recta de la altitud—, que son los que dicen dónde
  # está la información cuando no hay vecinas cerca.
  # -------------------------------------------------------------------
  message("  E8 · Validar según la pregunta")
  K8 <- 5L
  dep8 <- est$departamento
  predice_knn <- function(fuera) vapply(seq_len(n_est), function(i) {
    cand <- which(!fuera(i))
    mean(temp[cand[order(D6[i, cand])[seq_len(K8)]]])
  }, numeric(1))
  una <- function(i) seq_len(n_est) == i
  su_dep <- function(i) dep8 == dep8[i]
  p_una <- predice_knn(una)
  p_dep <- predice_knn(su_dep)
  rmse8 <- function(p) sqrt(mean((temp - p)^2))
  # Los dos predictores sin vecinas, siempre sin el departamento de la estación.
  p_media <- vapply(seq_len(n_est), function(i) mean(temp[!su_dep(i)]), numeric(1))
  p_recta <- vapply(seq_len(n_est), function(i) {
    b <- coef(lm(temp[!su_dep(i)] ~ alt6[!su_dep(i)]))
    b[[1]] + b[[2]] * alt6[i]
  }, numeric(1))
  # Cuántas de las cinco vecinas de cada estación son de su departamento.
  mismas <- vapply(seq_len(n_est), function(i) sum(dep8[vec6[i, ]] == dep8[i]), numeric(1))
  dist_vec <- function(fuera) mean(vapply(seq_len(n_est), function(i) {
    cand <- which(!fuera(i)); mean(sort(D6[i, cand])[seq_len(K8)]) }, numeric(1)))
  solas <- names(which(table(dep8) == 1L))
  if (!("Vaupés" %in% solas))
    stop("E8: Vaupés ya no tiene una sola estación; el enunciado la usa de ejemplo")
  r_una <- rmse8(p_una); r_dep <- rmse8(p_dep); r_media <- rmse8(p_media); r_recta <- rmse8(p_recta)
  # Ronda 2 (V-02): EL PROMEDIO DE LA RED NO ES EL ERROR DE CADA SITIO. El
  # 5,47 de dejar fuera el departamento no vale para Vaupés: allí las vecinas
  # de fuera están lejos pero a su misma altura, y aciertan. Lo que manda en
  # el error no es la distancia a las vecinas sino la diferencia de altitud
  # con ellas, y se mide: la correlación del error absoluto con esa
  # diferencia, y el RMSE de las dos mitades de la red.
  vec_fuera <- t(vapply(seq_len(n_est), function(i) {
    cand <- which(!su_dep(i)); cand[order(D6[i, cand])[seq_len(K8)]] }, numeric(K8)))
  stopifnot(max(abs(rowMeans(matrix(temp[vec_fuera], ncol = K8)) - p_dep)) < 1e-12)
  dif_alt <- abs(alt6 - rowMeans(matrix(alt6[vec_fuera], ncol = K8)))
  err_dep <- p_dep - temp
  cor_err_alt <- cor(abs(err_dep), dif_alt)
  parecidas <- dif_alt <= median(dif_alt)
  r_parecidas <- sqrt(mean(err_dep[parecidas]^2)); r_distintas <- sqrt(mean(err_dep[!parecidas]^2))
  # Ronda 3 (R-05, R-06). La distancia a las vecinas NO decide el error, y se
  # da su cifra. Y la mitad de la mediana es un corte grueso: en ella la
  # recta todavía gana a las vecinas. Las vecinas solo ganan donde la
  # diferencia de altitud es de decenas de metros, que es el caso de Vaupés.
  dist_fuera <- rowMeans(matrix(D6[cbind(rep(seq_len(n_est), K8), as.vector(vec_fuera))], ncol = K8))
  cor_err_dist <- cor(abs(err_dep), dist_fuera)
  err_recta <- p_recta - temp
  r_recta_parecidas <- sqrt(mean(err_recta[parecidas]^2))
  UMBRAL_ALT8 <- 100L
  muy <- dif_alt <= UMBRAL_ALT8
  r_knn_muy <- sqrt(mean(err_dep[muy]^2)); r_recta_muy <- sqrt(mean(err_recta[muy]^2))
  if (!(abs(cor_err_dist) < 0.3))
    stop("E8: el error sin el departamento pasa a depender de la distancia a las vecinas")
  if (!(r_recta_parecidas < r_parecidas) || !(r_knn_muy < r_recta_muy) || sum(muy) < 30L)
    stop("E8: la recta ya no gana en la mitad de la mediana, o las vecinas ya no ganan donde la ",
         "diferencia de altitud es de decenas de metros")
  i_ej <- which(dep8 == "Vaupés")
  err_ej_knn <- abs(err_dep[i_ej]); err_ej_recta <- abs(p_recta[i_ej] - temp[i_ej])
  dist_ej <- mean(D6[i_ej, vec_fuera[i_ej, ]])
  # Lo que la lectura afirma del ejemplo y de la red.
  if (!(cor_err_alt > 0.8) || !(r_distintas > 3 * r_parecidas))
    stop("E8: el error sin el departamento ya no sigue a la diferencia de altitud con las vecinas")
  stopifnot(abs(dist_fuera[i_ej] - dist_ej) < 1e-9)
  if (!parecidas[i_ej] || !muy[i_ej] || !(err_ej_knn < 0.5 * r_una) || !(err_ej_recta > err_ej_knn) ||
      !(dist_ej > dist_vec(su_dep)))
    stop("E8: Vaupés ya no es el caso que la lectura cuenta (vecinas lejos y a su altura, error ",
         "pequeño, y la recta peor que las vecinas)")
  # Lo que la lectura afirma.
  if (!(r_dep > 1.3 * r_una))
    stop("E8: dejar fuera el departamento ya no empeora claramente al kNN")
  if (!(abs(r_dep / r_media - 1) < 0.05))
    stop("E8: el kNN sin el departamento ya no queda al nivel de la media de las demás")
  if (!(r_recta < 0.5 * r_una))
    stop("E8: la recta de la altitud ya no gana con claridad al kNN")

  E$e8 <- list(
    titulo = "Validar según la pregunta",
    modulos = list(10L),
    enunciado = paste0(
      "Con `", basename(ARCHIVO_E3), "`, predice la temperatura de cada ",
      "estación con la media de las ", K8, " estaciones más próximas, que es ",
      "el modelo del módulo 10. (a) Valídalo de dos maneras: dejando fuera ",
      "solo la estación que se predice, y dejando fuera todas las de su ",
      "departamento (columna `departamento`). Calcula el RMSE de cada una. ",
      "(b) Sin el departamento, compara ese modelo con dos que no usan ",
      "vecinas: la media de las estaciones que quedan, y la recta de la ",
      "temperatura sobre la altitud ajustada con las que quedan. (c) ¿Cuál ",
      "de las dos validaciones de (a) usarías para decir cuánto se equivoca ",
      "el modelo al rellenar entre estaciones, y cuál para decir cuánto se ",
      "equivocaría en un departamento sin estaciones? ¿Es esa la cifra que ",
      "hay que esperar en Vaupés, que tiene una sola estación, a ",
      alt6[i_ej], " m de altitud?"),
    pasos = list(
      list(paso = "Estaciones", valor = as.integer(n_est)),
      list(paso = "Desviación típica de la temperatura (°C)", valor = r10(sd(temp))),
      list(paso = "(a) RMSE dejando fuera la estación", valor = r10(r_una)),
      list(paso = "(a) RMSE dejando fuera el departamento", valor = r10(r_dep)),
      list(paso = "(a) Vecinas del mismo departamento (%)",
           valor = r10(100 * sum(mismas) / (K8 * n_est))),
      list(paso = "(a) Km a las vecinas, sin la estación",
           valor = r10(dist_vec(una))),
      list(paso = "(a) Km a las vecinas, sin el departamento",
           valor = r10(dist_vec(su_dep))),
      list(paso = "(b) RMSE de la media de las demás", valor = r10(r_media)),
      list(paso = "(b) RMSE de la recta de la altitud", valor = r10(r_recta)),
      list(paso = "(c) Departamentos con una sola estación", valor = as.integer(length(solas))),
      list(paso = "(c) Correlación del error con la diferencia de altitud",
           valor = r10(cor_err_alt)),
      list(paso = "(c) RMSE, mitad con vecinas a altitud parecida", valor = r10(r_parecidas)),
      list(paso = "(c) RMSE, la otra mitad", valor = r10(r_distintas)),
      list(paso = "(c) Correlación del error con la distancia a las vecinas",
           valor = r10(cor_err_dist)),
      list(paso = sprintf("(c) Estaciones a %d m o menos de sus vecinas", UMBRAL_ALT8),
           valor = as.integer(sum(muy))),
      list(paso = "(c) En ellas, RMSE de las vecinas", valor = r10(r_knn_muy)),
      list(paso = "(c) En ellas, RMSE de la recta", valor = r10(r_recta_muy)),
      list(paso = "(c) Vaupés: error de las vecinas (°C)", valor = r10(err_ej_knn)),
      list(paso = "(c) Vaupés: error de la recta (°C)", valor = r10(err_ej_recta))
    ),
    solucion = list(
      archivo = ARCHIVO_E3, n = as.integer(n_est), k = K8,
      sd_temperatura = r10(sd(temp)),
      rmse_sin_estacion = r10(r_una), rmse_sin_departamento = r10(r_dep),
      razon = r10(r_dep / r_una),
      inflacion_pct = r10(100 * (r_dep / r_una - 1)),
      pct_vecinas_mismo_departamento = r10(100 * sum(mismas) / (K8 * n_est)),
      dist_vecinas_sin_estacion_km = r10(dist_vec(una)),
      dist_vecinas_sin_departamento_km = r10(dist_vec(su_dep)),
      rmse_media = r10(r_media), rmse_recta = r10(r_recta),
      n_departamentos = as.integer(length(unique(dep8))),
      n_departamentos_una_estacion = as.integer(length(solas)),
      ejemplo = "Vaupés",
      # Ronda 2: dónde falla el modelo sin el departamento, y el ejemplo
      cor_error_dif_altitud = r10(cor_err_alt),
      dif_altitud_mediana_m = r10(median(dif_alt)),
      rmse_altitud_parecida = r10(r_parecidas), rmse_altitud_distinta = r10(r_distintas),
      cor_error_distancia = r10(cor_err_dist),
      rmse_recta_altitud_parecida = r10(r_recta_parecidas),
      umbral_altitud_m = UMBRAL_ALT8, n_altitud_muy_parecida = as.integer(sum(muy)),
      rmse_vecinas_muy_parecida = r10(r_knn_muy), rmse_recta_muy_parecida = r10(r_recta_muy),
      ejemplo_altitud_m = as.integer(alt6[i_ej]),
      ejemplo_dif_altitud_m = r10(dif_alt[i_ej]),
      ejemplo_dist_vecinas_km = r10(dist_ej),
      ejemplo_error_vecinas = r10(err_ej_knn), ejemplo_error_recta = r10(err_ej_recta)
    ),
    lectura = paste0(
      "(a) Dejando fuera solo la estación, el RMSE es ", f5(r_una),
      " °C. Dejando fuera su departamento sube a ", f5(r_dep), ", un ",
      f5(100 * (r_dep / r_una - 1)), " % más. El modelo es el mismo en ",
      "las dos. Cambia de dónde salen las vecinas: sin la estación, el ",
      f5(100 * sum(mismas) / (K8 * n_est)), " % son de su mismo ",
      "departamento y están, en promedio, a ", f5(dist_vec(una)),
      " km; sin el departamento hay que ir a buscarlas a ",
      f5(dist_vec(su_dep)), " km.",
      "\n\n(b) Sin el departamento, la media de las estaciones que quedan ",
      "da un RMSE de ", f5(r_media), ": el modelo de las vecinas, con ",
      f5(r_dep), ", apenas lo mejora. La recta de la altitud, en cambio, da ",
      f5(r_recta), ", menos que las vecinas incluso cuando estas pueden ser ",
      "del mismo departamento. En el promedio de la red, lo que sirve para ",
      "predecir lejos no son las estaciones próximas, sino una variable que ",
      "se conoce en el sitio nuevo.",
      "\n\n(c) Depende de la pregunta, y las dos cifras son correctas. Para ",
      "rellenar entre estaciones, el sitio nuevo tendrá vecinas tan cerca ",
      "como las tiene una estación cualquiera, y la primera validación ",
      "imita esa situación. Para un departamento sin estaciones la que la ",
      "imita es la segunda. Pero la segunda da un promedio de toda la red, y ",
      "ese promedio no es el error de cada sitio. Lo que decide el error de ",
      "las vecinas de fuera no es lo lejos que están, sino a qué altura. La ",
      "correlación del error absoluto con la distancia media a esas vecinas ",
      "es ", menos(cor_err_dist), ". Con la diferencia entre la altitud de ",
      "la estación y la altitud media de sus vecinas es ", f5(cor_err_alt),
      ". En la mitad de la red donde esa diferencia es menor el RMSE es ",
      f5(r_parecidas), ", y en la otra mitad, ", f5(r_distintas), ". Esa ",
      "mitad es un corte grueso, y en ella la recta de la altitud todavía ",
      "gana, con ", f5(r_recta_parecidas), ". Las vecinas ganan donde la ",
      "diferencia es de decenas de metros: en las ", sum(muy), " estaciones ",
      "que están a ", UMBRAL_ALT8, " m o menos de la altitud media de sus ",
      "vecinas, el RMSE de las vecinas es ", f5(r_knn_muy), " y el de la ",
      "recta, ", f5(r_recta_muy), ".",
      "\n\nVaupés es de ese grupo. Su estación tiene las vecinas de fuera a ",
      sprintf("%.1f", dist_ej), " km, pero a una altitud media que difiere ",
      "de la suya en ", sprintf("%.1f", dif_alt[i_ej]), " m, y sin su ",
      "departamento las vecinas se equivocan en ", sprintf("%.2f", err_ej_knn),
      " °C. La recta de la altitud, que gana en el promedio de la red, se ",
      "equivoca ahí en ", sprintf("%.2f", err_ej_recta), ". Así que en Vaupés ",
      "no hay que esperar ni ", f5(r_una), " ni ", f5(r_dep), ". La ",
      "validación correcta para un sitio sin vecinas cerca es la segunda, y ",
      "lo que hay que leer en ella no es su promedio, sino el error de las ",
      "estaciones que se parecen al sitio. Es una sola estación, y por eso ",
      "es un ejemplo y no una estimación: Vaupés es uno de los ",
      length(solas), " departamentos con una sola.")
  )

  E$meta <- list(capitulo = 1L, semilla = SEMILLA, n_ejercicios = 8L,
                 generado = format(Sys.Date()), r = R.version.string)

  write_json(E, file.path(SALIDAS, "cap1_soluciones.json"),
             auto_unbox = TRUE, digits = 10, pretty = TRUE, na = "null")
  kb <- file.size(file.path(SALIDAS, "cap1_soluciones.json")) / 1024
  message(sprintf("\ncap1_soluciones.json  %.1f KB", kb))
  message(sprintf("  E1 · las muertes de Broad St se alejan un %.2f %% al quitar la bomba",
                  E$e1$solucion$exceso_pct))
  message(sprintf("  E2 · e.e. %.5f -> %.5f (factor %.4f); zona de desacuerdo de %.4f puntos",
                  E$e2$solucion$ee_iid, E$e2$solucion$ee_bloques,
                  E$e2$solucion$factor, E$e2$solucion$ancho_zona_desacuerdo))
  message(sprintf("  E3 · rho medio %.5f -> n_eff %.2f de %d, techo %.2f (25 alcanzable: %s; 50: %s)",
                  E$e3$solucion$rho_medio, E$e3$solucion$n_eff,
                  E$e3$solucion$n, E$e3$solucion$techo,
                  E$e3$solucion$objetivo_25_alcanzable,
                  E$e3$solucion$objetivo_50_alcanzable))
  message(sprintf("  E4 · r: %.5f (%d muni) -> %.5f (%d congl.) -> %.5f (%d dptos)",
                  esc_mun$r, esc_mun$n, esc_int$r, esc_int$n, esc_dep$r, esc_dep$n))
  message(sprintf("  E1 · nulo: factor medio %.5f (sd %.5f); %d de %d alcanzan el observado",
                  E$e1$solucion$nulo$media_factor, E$e1$solucion$nulo$sd_factor,
                  E$e1$solucion$nulo$n_mayor_o_igual, E$e1$solucion$nulo$n_recolocaciones))
  message(sprintf("  E5 · tasa media %.5f frente a la del estado %.5f",
                  E$e5$solucion$nc$tasa_media, E$e5$solucion$nc$tasa_estado))
  message(sprintf("  E6 · I: temperatura %.5f, altitud %.5f, residuos %.5f",
                  E$e6$solucion$I_temperatura, E$e6$solucion$I_altitud, E$e6$solucion$I_residuos))
  message(sprintf("  E7 · %d vértices, %.5f bytes por vértice",
                  E$e7$solucion$departamentos$vertices, E$e7$solucion$departamentos$bytes_por_vertice))
  message(sprintf("  E8 · RMSE: sin la estación %.5f, sin el departamento %.5f, recta %.5f",
                  E$e8$solucion$rmse_sin_estacion, E$e8$solucion$rmse_sin_departamento,
                  E$e8$solucion$rmse_recta))
  invisible(E)
}


# =====================================================================
# CAPÍTULO 2 — «SIG, sistemas de referencia y georreferenciación con sf»
# =====================================================================
#
# CINCO ejercicios y no cuatro. Es una desviación del molde del capítulo
# 1 y va declarada: Javier la decidió el 2026-08-04 porque este capítulo
# cubre DOS semanas de clase (2 y 3) y porque sus errores —el CRS mal
# puesto, el orden lon/lat, el buffer en grados— son los que de verdad se
# cometen en la práctica. Un ejercicio más es barato; un estudiante que
# reproyecta mal en el proyecto integrador, no.
#
# Y ONCE desde R5 · T5.2 (2026-12-11): el plan pidió práctica para los
# módulos que no tenían (3, 5, 6, 7, 10 y 11), y van del 6 al 11, detrás
# de los cinco de antes para no mover los números que la prosa cita.
solucion_cap2 <- function() {
  message("Capítulo 2 · los once ejercicios guiados")
  set.seed(SEMILLA)
  E <- list()

  # Medir sobre el elipsoide y sobre la esfera, a propósito. Es la misma
  # separación que hace genera_cap2.R y por el mismo motivo: la esfera de
  # s2 infla las áreas un 0,44 % sobre Colombia, y ese 0,44 % se cuela
  # dentro de cualquier razón que la use de referencia.
  con_s2 <- function(usar, expr) {
    antes <- suppressMessages(sf_use_s2(usar))
    on.exit(suppressMessages(sf_use_s2(antes)))
    suppressMessages(force(expr))
  }
  area_elip <- function(x) con_s2(FALSE, as.numeric(st_area(x)))
  dist_elip <- function(a, b) con_s2(FALSE, as.numeric(st_distance(a, b, by_element = TRUE)))
  # Los miles, con el espacio fino U+202F de todo el capítulo (`ent()` en el
  # ensamblador): no deja partir la cifra entre dos líneas (C2-25, H10).
  mil <- function(x) formatC(as.numeric(x), format = "d", big.mark = "\u202f")
  f5 <- function(x) formatC(as.numeric(x), format = "f", digits = 5)

  # -------------------------------------------------------------------
  # E1 · Un informe de áreas por departamento
  #
  # R5 · T5.2 (C2-06, C2-07, C2-08, X4). La versión anterior pedía tres
  # municipios y el archipiélago, y el módulo 4 publica ya esa respuesta
  # entera (el peor caso y la mediana de los municipios continentales, y los
  # dos del archipiélago que la invierten). Ahora el objeto es OTRO, el
  # departamento —que el módulo 4 no publica—, y hay una tercera opción que
  # el módulo 4 no mide: poner cada departamento en su propia zona de
  # MAGNA-SIRGAS. Es la opción que vuelve a mover la recomendación.
  # -------------------------------------------------------------------
  message("  E1 · un informe de áreas por departamento")
  muni <- st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
  muni_completo <- carga_municipios()
  if (!identical(muni$divipola, muni_completo$divipola))
    stop("E1: el extracto no tiene los municipios de la capa completa en su orden")
  ZONAS <- 3114:3118
  wkt_de <- function(codigo, patron) {
    w <- st_crs(codigo)$wkt
    regmatches(w, regexec(patron, w))[[1]][2]
  }
  meridiano <- vapply(ZONAS, function(z)
    as.numeric(sub(".*\\+lon_0=([-0-9.]+) .*", "\\1", st_crs(z)$proj4string)), numeric(1))
  nombre_zona <- vapply(ZONAS, wkt_de, "", patron = '^[A-Z]+CRS\\["([^"]+)"')
  caja_zona <- t(vapply(ZONAS, function(z)
    as.numeric(strsplit(wkt_de(z, 'BBOX\\[([-0-9.,]+)\\]'), ",")[[1]]), numeric(4)))   # lat, lon, lat, lon
  if (!all(grepl("^MAGNA-SIRGAS / Colombia .* zone$", nombre_zona)) || any(diff(meridiano) != 3))
    stop("E1: 3114-3118 ya no son las cinco zonas de MAGNA-SIRGAS, a 3° una de otra")
  por_dpto <- function(m) {
    ll <- st_transform(m, 4326)
    dp <- m$departamento
    suma <- function(a) tapply(a, dp, sum)
    ver <- suma(area_elip(ll))
    err <- function(crs) 100 * (suma(as.numeric(st_area(st_transform(ll, crs)))) / ver - 1)
    lon_c <- con_s2(FALSE, vapply(split(st_geometry(ll), dp), function(g)
      suppressWarnings(st_coordinates(st_centroid(st_union(g))))[1], numeric(1)))
    dist_mer <- abs(outer(lon_c, meridiano, "-"))
    zona <- ZONAS[apply(dist_mer, 1, which.min)]
    # cuánto le falta a cada departamento para cambiar de zona (grados)
    holgura <- apply(dist_mer, 1, function(d) diff(sort(d))[1])
    ez <- vapply(seq_along(ver), function(k) {
      i <- dp == names(ver)[k]
      100 * (sum(as.numeric(st_area(st_transform(ll[i, ], zona[k])))) / ver[k] - 1)
    }, numeric(1))
    list(nombre = names(ver), ver = as.numeric(ver), e3116 = as.numeric(err(3116)),
         e9377 = as.numeric(err(9377)), ezona = ez, zona = zona, lon_c = as.numeric(lon_c),
         holgura = as.numeric(holgura))
  }
  P <- por_dpto(muni); Pc <- por_dpto(muni_completo)
  if (!identical(P$zona, Pc$zona)) stop("E1: el extracto cambia la zona de algún departamento")
  if (min(P$holgura) < 0.001)
    stop("E1: algún centroide queda a menos de 0.001° de cambiar de zona: la asignación no es estable")
  isla <- grepl("^Archip", P$nombre)
  if (sum(isla) != 1L) stop("E1: no hay exactamente un departamento insular")
  ab <- function(x) abs(x[!isla])
  resumen <- function(x) c(peor = max(ab(x)), mediano = stats::median(ab(x)))
  r3 <- resumen(P$e3116); r9 <- resumen(P$e9377); rz <- resumen(P$ezona)
  gana_9377 <- sum(abs(P$e9377) < abs(P$e3116))
  gana_zona <- sum(abs(P$ezona) < abs(P$e9377))
  i_isla <- which(isla)
  z_isla <- which(ZONAS == P$zona[i_isla])
  isla_en_su_zona <- P$lon_c[i_isla] >= caja_zona[z_isla, 2] && P$lon_c[i_isla] <= caja_zona[z_isla, 4]
  peor_de <- function(x) P$nombre[!isla][which.max(ab(x))]
  # Lo que la lectura afirma, medido: la zona propia gana el peor caso y la
  # mediana continentales; 9377 gana a 3116 el peor caso y pierde la mediana;
  # el archipiélago es el peor de 3116 y de 9377; y fuera del área de uso de su zona.
  if (!(rz["peor"] < r9["peor"] && rz["mediano"] < r3["mediano"] && r9["peor"] < r3["peor"] &&
        r3["mediano"] < r9["mediano"]))
    stop("E1: el orden de los tres criterios ya no es el que la lectura describe")
  if (!(abs(P$e3116[i_isla]) > max(ab(P$e3116)) && abs(P$e9377[i_isla]) > max(ab(P$e9377))))
    stop("E1: el archipiélago ya no es el peor departamento de 3116 y de 9377")
  if (isla_en_su_zona) stop("E1: el archipiélago cae dentro del área de uso de su zona, y la lectura dice que no")
  if (!(abs(P$ezona[i_isla]) < abs(P$e3116[i_isla]) && abs(P$ezona[i_isla]) < abs(P$e9377[i_isla])))
    stop("E1: en el archipiélago su zona ya no se equivoca menos que 3116 y 9377")
  dif_pp <- max(abs(c(P$e3116 - Pc$e3116, P$e9377 - Pc$e9377, P$ezona - Pc$ezona)))
  rc <- list(r3 = resumen(Pc$e3116), r9 = resumen(Pc$e9377), rz = resumen(Pc$ezona))
  mismo_orden <- rc$rz["peor"] < rc$r9["peor"] && rc$r9["peor"] < rc$r3["peor"] &&
    rc$rz["mediano"] < rc$r3["mediano"] && rc$r3["mediano"] < rc$r9["mediano"] &&
    sum(abs(Pc$e9377) < abs(Pc$e3116)) == gana_9377 && sum(abs(Pc$ezona) < abs(Pc$e9377)) == gana_zona
  if (!mismo_orden) stop("E1: con el polígono completo las respuestas ya no son las del extracto")
  n_zona <- vapply(ZONAS, function(z) sum(P$zona == z), integer(1))
  ndp <- length(P$nombre)

  E$e1 <- list(
    titulo = "Un informe de áreas por departamento",
    modulos = c(4L),
    enunciado = paste(
      "El módulo 4 comparó EPSG:3116 y EPSG:9377 municipio a municipio. Aquí el",
      "encargo es otro: un informe con el área de cada DEPARTAMENTO. Con",
      "`cap2_municipios.gpkg` (el extracto simplificado), calcula el área de cada",
      "departamento como la suma de la de sus municipios, sobre el elipsoide",
      "(`sf_use_s2(FALSE)` y `st_area` sobre lon/lat), en EPSG:3116 y en",
      sprintf("EPSG:9377. (a) ¿En cuántos de los %d departamentos se equivoca menos 9377?", ndp),
      "(b) Sin el archipiélago de San Andrés, ¿cuál es el peor error y el",
      "mediano de cada uno? (c) Ahora pon cada departamento en su propia zona de",
      "MAGNA-SIRGAS (de EPSG:3114 a EPSG:3118): la de meridiano central más",
      "cercano a la longitud del centroide del departamento. ¿Cuántos van a",
      "cada zona, cuál es el peor error y el mediano sin el archipiélago, y en cuántos",
      "departamentos se equivoca menos que 9377? (d) ¿Qué pasa con el archipiélago? ¿Con",
      "qué área harías el informe? Y si las áreas tuvieran que salir de una capa plana",
      "—porque en ella se cortan, se unen o se bufferizan—, ¿qué sistema usarías, y cuál",
      "para un mapa del país entero?"),
    pista = paste(
      "El meridiano central de cada zona está en su definición: `st_crs(3114)$proj4string`",
      "lo trae como `+lon_0`. Para el centroide basta la unión de los municipios de cada",
      "departamento en lon/lat. Y el error de un departamento sale de sumar ANTES de",
      "dividir: el área proyectada del departamento entre su área geodésica."),
    pasos = list(
      list(paso = "Departamentos", valor = as.integer(ndp)),
      list(paso = "(a) Departamentos en que 9377 se equivoca menos que 3116",
           valor = as.integer(gana_9377)),
      list(paso = "(b) Peor error sin el archipiélago: 3116 y 9377 (%)",
           valor = r10(c(r3["peor"], r9["peor"]))),
      list(paso = "(b) Error mediano sin el archipiélago: 3116 y 9377 (%)",
           valor = r10(c(r3["mediano"], r9["mediano"]))),
      list(paso = "(c) Departamentos en cada zona, de 3114 a 3118", valor = n_zona),
      list(paso = "(c) Cada uno en su zona: peor y mediano sin el archipiélago (%)",
           valor = r10(c(rz["peor"], rz["mediano"]))),
      list(paso = "(c) Departamentos en que su zona se equivoca menos que 9377",
           valor = as.integer(gana_zona)),
      list(paso = "(d) El archipiélago en 3116, en 9377 y en su zona (%)",
           valor = r10(abs(c(P$e3116[i_isla], P$e9377[i_isla], P$ezona[i_isla])))),
      list(paso = "(d) Su zona, y si el archipiélago cae en su área de uso",
           valor = sprintf("EPSG:%d; %s", P$zona[i_isla], if (isla_en_su_zona) "sí" else "no"))
    ),
    solucion = list(
      n_departamentos = as.integer(ndp),
      departamentos = P$nombre,
      area_elipsoide_km2 = r10(P$ver / 1e6),
      err_3116_pct = r10(P$e3116), err_9377_pct = r10(P$e9377), err_zona_pct = r10(P$ezona),
      zona = as.integer(P$zona),
      gana_9377 = as.integer(gana_9377),
      continente = list(peor_3116_pct = r10(r3[["peor"]]), peor_9377_pct = r10(r9[["peor"]]),
                        peor_zona_pct = r10(rz[["peor"]]),
                        mediano_3116_pct = r10(r3[["mediano"]]), mediano_9377_pct = r10(r9[["mediano"]]),
                        mediano_zona_pct = r10(rz[["mediano"]]),
                        peor_3116 = peor_de(P$e3116), peor_9377 = peor_de(P$e9377),
                        peor_zona = peor_de(P$ezona)),
      zonas = list(codigo = ZONAS, meridiano = r10(meridiano), nombre = nombre_zona,
                   n_departamentos = n_zona, holgura_min_grados = r10(min(P$holgura))),
      gana_zona = as.integer(gana_zona),
      isla = list(nombre = P$nombre[i_isla], err_3116_pct = r10(abs(P$e3116[i_isla])),
                  err_9377_pct = r10(abs(P$e9377[i_isla])), err_zona_pct = r10(abs(P$ezona[i_isla])),
                  zona = as.integer(P$zona[i_isla]), en_area_de_uso = as.logical(isla_en_su_zona)),
      # Lo que la simplificación del extracto mueve, frente al polígono completo.
      extracto = list(dif_err_max_pp = r10(dif_pp), mismas_respuestas = as.logical(mismo_orden))
    ),
    lectura = paste(
      sprintf(paste("Por departamento, 9377 se equivoca menos que 3116 en %d de %d, y el reparto",
                    "por criterios es el del módulo 4 a otra escala: 9377 gana el peor caso continental",
                    "(%s %% frente a %s %%, el de 3116 en %s) y pierde la mediana (%s %% frente a %s %%),",
                    "porque su factor de escala se paga en todas partes. La tercera opción gana las dos:",
                    "con cada departamento en la zona de meridiano más cercano, el peor error continental",
                    "baja a %s %% y el mediano a %s %%, y se equivoca menos que 9377 en %d de los %d. Una",
                    "zona de 3° de ancho deja a todo departamento cerca de su meridiano; un solo sistema",
                    "para el país no puede."),
              gana_9377, ndp, formatC(r9[["peor"]], format = "f", digits = 5),
              formatC(r3[["peor"]], format = "f", digits = 5), peor_de(P$e3116),
              formatC(r9[["mediano"]], format = "f", digits = 5),
              formatC(r3[["mediano"]], format = "f", digits = 5),
              formatC(rz[["peor"]], format = "f", digits = 5),
              formatC(rz[["mediano"]], format = "f", digits = 5), gana_zona, ndp),
      sprintf(paste("El archipiélago es el peor de 3116 y de 9377 (%s %% y %s %%). Su zona, la",
                    "%s, lo deja en %s %%, aunque según el registro EPSG el archipiélago queda fuera",
                    "del área de uso de esa zona, como de las otras cuatro: es la más cercana, no la suya."),
              formatC(abs(P$e3116[i_isla]), format = "f", digits = 5),
              formatC(abs(P$e9377[i_isla]), format = "f", digits = 5),
              sprintf("EPSG:%d", P$zona[i_isla]),
              formatC(abs(P$ezona[i_isla]), format = "f", digits = 5)),
      "La recomendación vuelve a moverse, y por el motivo del módulo 4: cambió el PARA QUÉ.",
      "Para el informe, la referencia ya está calculada: el área sobre el elipsoide, contra la",
      "que se midió todo el ejercicio. Un área que solo se publica puede salir de ahí, siempre",
      "que el informe diga sobre qué superficie se midió, como pide la regla operativa del",
      "módulo 6. Su primera parte, proyectar antes de medir, manda en cuanto la",
      "geometría se opera en el plano: si las áreas tienen que salir de una capa en la que se",
      "cortan, se unen o se bufferizan, cada departamento en su zona; para un mapa o un cálculo",
      "del país entero, donde todo tiene que estar en un mismo plano, 9377, cuya área de uso es",
      "el país entero.",
      sprintf(paste("Las cifras salen del extracto. Frente al polígono completo, cada error se",
                    "mueve como mucho %s puntos porcentuales, y ninguna respuesta cambia."),
              formatC(dif_pp, format = "f", digits = 5)))
  )

  # -------------------------------------------------------------------
  # E2 · El buffer que no mide lo que dice
  #
  # La primera versión de este ejercicio usaba las 361 estaciones del
  # IDEAM y un radio de 5 km, y la respuesta era CERO: Colombia está casi
  # sobre el ecuador, así que 5/111,32 grados mide 4,98 km y no cambia
  # ninguna cuenta. Cierto y didácticamente inútil. Se cambia a las 2 209
  # sedes de Bogotá, que están mil veces más juntas, y ahí el mismo error
  # sí mueve un número que alguien usaría. El caso ecuatorial no se tira:
  # se convierte en la última pregunta del enunciado.
  # -------------------------------------------------------------------
  message("  E2 · el buffer que no mide lo que dice")
  cole2 <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)     # = bogota_colegios.gpkg (R3 · T3.3)
  cole2_ll <- st_transform(cole2, 4326)
  cole2_m <- st_transform(cole2, 9377)
  lat2 <- st_coordinates(cole2_ll)[, 2]
  RADIOS <- c(200, 500, 1000)
  # EL EJERCICIO NO SE PODÍA HACER COMO ESTABA ESCRITO (ronda 1 del capítulo
  # 2, 2026-12-03). El enunciado pedía `st_buffer(x, (r/1000)/111.32)` sobre
  # EPSG:4326 sin decir nada de s2, y la solución se calculaba con s2
  # APAGADO. Con s2 encendido —que es como viene sf— `dist` sobre lon/lat se
  # toma en METROS (lo dice la ayuda de `st_buffer`): el «buffer de 500 m»
  # mide milímetros y casi todas las cuentas salen cambiadas. Ahora el
  # enunciado lo pide apagado y pregunta además qué pasa si no se apaga, y
  # aquí se calculan las dos cosas.
  buf <- lapply(RADIOS, function(m) {
    nb <- lengths(st_intersects(st_buffer(st_geometry(cole2_m), m),
                                st_geometry(cole2_m))) - 1L
    bm <- con_s2(FALSE, suppressWarnings(
      st_buffer(st_geometry(cole2_ll), (m / 1000) / 111.32)))
    nm <- con_s2(FALSE, lengths(st_intersects(bm, st_geometry(cole2_ll)))) - 1L
    # lo mismo SIN apagar s2: la distancia va en metros
    bs <- con_s2(TRUE, st_buffer(st_geometry(cole2_ll), (m / 1000) / 111.32))
    ns <- con_s2(TRUE, lengths(st_intersects(bs, st_geometry(cole2_ll)))) - 1L
    list(radio_m = m, total_bien = as.integer(sum(nb)), total_grados = as.integer(sum(nm)),
         n_cambian = as.integer(sum(nb != nm)), pct_cambian = r10(100 * mean(nb != nm)),
         sesgo_total = as.integer(sum(nm) - sum(nb)),
         # el sentido: [sedes con vecinos de menos, sedes con vecinos de más]
         sentido = as.integer(c(sum(nm < nb), sum(nm > nb))),
         # sin apagar s2: [sedes con la cuenta cambiada, total de vecinos contados]
         con_s2 = as.integer(c(sum(nb != ns), sum(ns))))
  })
  # CUÁNTO MIDE DE VERDAD un buffer de d grados, MEDIDO sobre el elipsoide.
  # Antes salía de dos constantes (111.132 y 111.320·cos φ, la segunda de la
  # esfera) y daba un radio norte-sur de 499.16 m, mayor que el este-oeste:
  # al revés de lo que es. A la latitud de Bogotá el grado de latitud es MÁS
  # CORTO que el de longitud sobre el elipsoide, y los dos son más cortos que
  # los 111.32 km de la conversión, que es el grado de longitud EN EL
  # ECUADOR. Cada dirección tiene su causa (verificador de la ronda 1; la
  # primera redacción negaba el coseno en las dos): de norte a sur falla la
  # constante, porque el grado de latitud es más corto que ella; de este a
  # oeste, el coseno de la latitud, que en Bogotá resta muy poco. Se
  # comprueban las dos cosas antes de escribirlas.
  pt <- function(lo, la) st_sfc(st_point(c(lo, la)), crs = 4326)
  d500 <- 0.5 / 111.32
  lon2 <- mean(st_coordinates(cole2_ll)[, 1])
  radio_ns_m <- function(la) dist_elip(pt(lon2, la), pt(lon2, la + d500))
  radio_eo_m <- function(la) dist_elip(pt(lon2, la), pt(lon2 + d500, la))
  km_grado_lat <- function(la) dist_elip(pt(lon2, la - 0.5), pt(lon2, la + 0.5)) / 1000
  km_grado_lon <- function(la) dist_elip(pt(lon2 - 0.5, la), pt(lon2 + 0.5, la)) / 1000
  LAT_OSLO <- 59.9139
  if (!(km_grado_lat(mean(lat2)) < km_grado_lon(mean(lat2)) && km_grado_lon(mean(lat2)) < 111.32))
    stop("E2: en Bogotá el grado de latitud ya no es más corto que el de longitud, o alguno pasa de 111.32 km")
  if (!(radio_ns_m(mean(lat2)) < radio_eo_m(mean(lat2)) && radio_eo_m(mean(lat2)) < 500))
    stop("E2: el buffer en grados ya no queda corto en las dos direcciones, y más de norte a sur, en Bogotá")
  if (!(abs(km_grado_lon(0) - 111.32) < 0.005 &&
        abs(111.32 * cos(mean(lat2) * pi / 180) - km_grado_lon(mean(lat2))) < 0.005))
    stop("E2: 111.32 km ya no es el grado de longitud en el ecuador, o el de Bogotá ya no es ese por el coseno")
  if (!((111.32 - km_grado_lon(mean(lat2))) < 0.6 * (111.32 - km_grado_lat(mean(lat2))) &&
        (111.32 - km_grado_lon(mean(lat2))) / 111.32 < 0.005))
    stop("E2: en Bogotá el coseno ya no resta poco (menos de medio punto, y menos que lo que le falta al grado de latitud)")
  if (!(radio_eo_m(LAT_OSLO) < 0.55 * radio_ns_m(LAT_OSLO)))
    stop("E2: en Oslo el buffer en grados ya no mide de este a oeste cerca de la mitad que de norte a sur")
  if (!all(vapply(buf, function(b) b$sentido[2] == 0L && b$sentido[1] > 0L, logical(1))))
    stop("E2: el buffer en grados ya no cuenta SIEMPRE de menos, y la lectura lo afirma")
  if (!all(vapply(buf, function(b) b$con_s2[1] > 3 * b$n_cambian, logical(1))))
    stop("E2: sin apagar s2 ya no se cambian muchas más cuentas que apagándolo")
  # el área de uno de esos buffers «de 500 m» con s2 encendido, en m²
  area_s2_m2 <- con_s2(FALSE, as.numeric(st_area(
    con_s2(TRUE, st_buffer(st_geometry(cole2_ll)[1], d500)))))

  E$e2 <- list(
    titulo = "Un buffer de 500 metros que no mide 500 metros",
    modulos = c(2L, 6L, 10L),
    enunciado = paste(
      sprintf("Con las %s sedes educativas de Bogotá, cuenta para cada una", mil(nrow(cole2))),
      sprintf("cuántas otras caen dentro de un radio de %s, %s y %s m.", mil(RADIOS[1]), mil(RADIOS[2]),
              mil(RADIOS[3])),
      "Hazlo dos veces: (a) proyectando a EPSG:9377 y usando",
      "`st_buffer(x, r)` en metros, y (b) dejando el objeto en EPSG:4326,",
      "apagando s2 con `sf_use_s2(FALSE)` y usando",
      "`st_buffer(x, (r/1000)/111.32)`, que es la conversión de kilómetros",
      "a grados en el ecuador. ¿A cuántas sedes les cambia la cuenta con",
      "cada radio? ¿La cuenta equivocada sale de más o de menos, y por",
      "qué? Después mide cuánto alcanza de verdad ese buffer en grados, de",
      "norte a sur y de este a oeste, a la latitud de Bogotá y a la de",
      "Oslo (59.9139°). Y para terminar: repite el apartado (b) SIN apagar",
      "s2. ¿Qué cambia, y por qué?"),
    pista = paste(
      "Cuenta los vecinos con `lengths(st_intersects(buffers, puntos)) - 1`: el -1 quita a la",
      "propia sede. Para el alcance real, mide con `st_distance` sobre el elipsoide la distancia",
      "entre un punto y el que está `(500/1000)/111.32` grados al norte, y al este."),
    pasos = list(
      list(paso = "Sedes", valor = nrow(cole2)),
      list(paso = "Radio 200 m · sedes con la cuenta cambiada",
           valor = as.integer(buf[[1]]$n_cambian)),
      list(paso = "Radio 500 m · sedes con la cuenta cambiada",
           valor = as.integer(buf[[2]]$n_cambian)),
      list(paso = sprintf("Radio %s m · sedes con la cuenta cambiada", mil(RADIOS[3])),
           valor = as.integer(buf[[3]]$n_cambian)),
      list(paso = "Un grado de latitud y uno de longitud a la latitud de Bogotá (km)",
           valor = r10(c(km_grado_lat(mean(lat2)), km_grado_lon(mean(lat2))))),
      list(paso = "Alcance real en Bogotá con 500 m nominales: norte-sur y este-oeste (m)",
           valor = r10(c(radio_ns_m(mean(lat2)), radio_eo_m(mean(lat2))))),
      list(paso = "Los mismos, a la latitud de Oslo (m)",
           valor = r10(c(radio_ns_m(LAT_OSLO), radio_eo_m(LAT_OSLO)))),
      list(paso = sprintf("Sin apagar s2 · sedes con la cuenta cambiada a %s, %s y %s m",
                          mil(RADIOS[1]), mil(RADIOS[2]), mil(RADIOS[3])),
           valor = vapply(buf, function(b) b$con_s2[1], integer(1))),
      list(paso = "Sin apagar s2 · área de un buffer «de 500 m» (m²)",
           valor = r10(area_s2_m2))
    ),
    solucion = list(
      n_sedes = nrow(cole2),
      radios = buf,
      lat_media_bogota = r10(mean(lat2)),
      # lo que mide un grado en Bogotá, y la constante con la que se convirtió
      km_por_grado = list(conversion = 111.32, longitud_ecuador = r10(km_grado_lon(0)),
                          latitud_bogota = r10(km_grado_lat(mean(lat2))),
                          longitud_bogota = r10(km_grado_lon(mean(lat2)))),
      # hasta dónde llega de verdad el buffer de 500 m «en grados»
      alcance_m = list(ns_bogota = r10(radio_ns_m(mean(lat2))), eo_bogota = r10(radio_eo_m(mean(lat2))),
                       ns_oslo = r10(radio_ns_m(LAT_OSLO)), eo_oslo = r10(radio_eo_m(LAT_OSLO))),
      # este-oeste entre norte-sur: por encima de 1, más ancho que alto
      forma_bogota = r10(radio_eo_m(mean(lat2)) / radio_ns_m(mean(lat2))),
      forma_oslo = r10(radio_eo_m(LAT_OSLO) / radio_ns_m(LAT_OSLO)),
      # sin apagar s2, `dist` va en metros: lo que mide el buffer «de 500 m»
      sin_apagar_s2 = list(dist_500 = r10(d500), dist_500_mm = r10(1000 * d500),
                           area_buffer_500_m2 = r10(area_s2_m2)),
      # el sesgo tiene SIGNO, y se recalcula en vez de afirmarse
      cuenta_de_menos = as.logical(all(vapply(buf, function(b) b$sesgo_total < 0, logical(1))))
    ),
    lectura = paste(
      "Con s2 apagado, el buffer en grados no mide 500 m en ninguna",
      sprintf("dirección: a la latitud de Bogotá alcanza %.2f m de norte a sur y",
              radio_ns_m(mean(lat2))),
      sprintf("%.2f m de este a oeste. Queda corto por los dos lados, y cada",
              radio_eo_m(mean(lat2))),
      "lado tiene su causa. 111.32 km es lo que mide un grado de LONGITUD",
      "en el ECUADOR. De norte a sur el buffer se queda corto por esa",
      sprintf("constante: aquí el grado de latitud mide %.2f km, no 111.32. De",
              km_grado_lat(mean(lat2))),
      "este a oeste se queda corto por el coseno de la latitud, que en",
      sprintf("Bogotá resta poco, la mitad que lo otro: el grado de longitud mide %.2f km (módulo 2).",
              km_grado_lon(mean(lat2))),
      "Las dos cosas empujan en el mismo sentido, y por eso el error es sistemático y no",
      "aleatorio: la cuenta en grados nunca sale de más, siempre de menos,",
      "porque se quedan fuera los vecinos que estaban justo en el borde; y",
      "CRECE con el radio, porque cuanto mayor es el círculo más vecinos",
      sprintf("hay cerca de su borde (%d, %d y %d sedes con la cuenta cambiada).",
              buf[[1]]$n_cambian, buf[[2]]$n_cambian, buf[[3]]$n_cambian),
      "El coseno solo manda lejos del ecuador: a la latitud de Oslo el mismo buffer",
      sprintf("alcanza %.2f m de norte a sur y solo %.2f m de este a oeste, la",
              radio_ns_m(LAT_OSLO), radio_eo_m(LAT_OSLO)),
      "mitad de lo que dice — y ese código se escribe una vez cerca del",
      "ecuador y se reutiliza en otra parte. Y lo del último apartado: sin",
      "apagar s2, `st_buffer` sobre longitud y latitud toma el número como",
      sprintf("METROS, así que %.5f ya no son grados sino metros —%.1f milímetros—,", d500, 1000 * d500),
      sprintf("el buffer ocupa %.5f m² (s2 lo arma con celdas, así que no es el área de un círculo de ese radio) y la cuenta sale cambiada en %s, %s y %s sedes.",
              area_s2_m2, mil(buf[[1]]$con_s2[1]), mil(buf[[2]]$con_s2[1]), mil(buf[[3]]$con_s2[1])),
      "El mismo código hace dos cosas distintas según un interruptor que",
      "no aparece en la línea: es el módulo 6, dentro de un buffer.")
  )

  # -------------------------------------------------------------------
  # E3 · Cazar coordenadas invertidas sin saber cuáles son
  #
  # R5 · T5.2 (C2-17, X3). El módulo 8 promete que este ejercicio mide
  # cuándo funciona la regla de detección y cuándo no, y la versión anterior
  # solo medía el caso en que funciona: la caja de Colombia acertaba de pleno
  # y el fallo se AFIRMABA en la lectura, con un país de ejemplo sin fuente.
  # Ahora hay dos reglas —la caja y el departamento declarado— y dos casos
  # medidos: el real, y uno con los rangos solapados, construido desplazando
  # en longitud las estaciones, los departamentos y la caja.
  # -------------------------------------------------------------------
  message("  E3 · cazar las coordenadas invertidas")
  # Las estaciones del IDEAM las usan E3, E4 y E6; se cargan una vez aquí.
  est <- st_transform(st_read("entrega/datos/taller1_estaciones.gpkg",     # = colombia_estaciones_clima.gpkg (R3 · T3.3)
                              quiet = TRUE), 4326)
  dptos <- st_transform(st_read("entrega/datos/taller1_departamentos.gpkg", quiet = TRUE), 4326)
  xy <- st_coordinates(est)
  n <- nrow(xy)
  set.seed(SEMILLA)
  malas <- sort(sample(n, round(0.12 * n)))       # el 12 % viene invertido
  verdad <- seq_len(n) %in% malas
  invierte <- function(m) { m[malas, ] <- m[malas, c(2, 1)]; m }
  CAJA <- c(lon_min = -82.0, lon_max = -66.5, lat_min = -4.5, lat_max = 13.5)
  regla_caja <- function(m, caja) !(m[, 1] >= caja[1] & m[, 1] <= caja[2] &
                                      m[, 2] >= caja[3] & m[, 2] <= caja[4])
  # El nombre sin tildes ni mayúsculas: la capa escribe «Bolivar», el IDEAM «Bolívar».
  normal <- function(x) tolower(chartr("áéíóúÁÉÍÓÚ", "aeiouAEIOU", x))
  declarado <- normal(est$departamento)
  nombre_dpto <- normal(dptos$shapeName)
  if (!all(declarado %in% nombre_dpto))
    stop("E3: algún departamento declarado no tiene polígono con su nombre en taller1_departamentos")
  # el polígono en que cae cada punto (NA si en ninguno), con s2 apagado: el plano lon/lat
  dpto_de <- function(m, geom) {
    p <- st_sfc(lapply(seq_len(nrow(m)), function(i) st_point(m[i, ])), crs = 4326)
    i <- con_s2(FALSE, st_intersects(p, geom))
    vapply(i, function(z) if (length(z)) nombre_dpto[z[1]] else NA_character_, "")
  }
  regla_dpto <- function(m, geom) { d <- dpto_de(m, geom); is.na(d) | d != declarado }
  conf <- function(s) as.integer(c(vp = sum(s & verdad), fp = sum(s & !verdad), fn = sum(!s & verdad)))
  bien_tras <- function(sucio, s, limpio) {
    a <- sucio; a[s, ] <- sucio[s, c(2, 1)]
    as.integer(sum(rowSums(abs(a - limpio)) < 1e-9))
  }
  sucio <- invierte(xy)
  s_caja <- regla_caja(sucio, CAJA)
  s_dpto <- regla_dpto(sucio, st_geometry(dptos))
  # Los falsos positivos del departamento, sin invertir nada: dónde cae la
  # estación según la capa frente a lo que declara su columna.
  fp_i <- which(s_dpto & !verdad)
  cae <- dpto_de(xy, st_geometry(dptos))[fp_i]
  if (!all(is.na(cae) | cae != declarado[fp_i]))
    stop("E3: un falso positivo del departamento sí cae en su departamento declarado")
  orig <- dptos$shapeName[match(cae, nombre_dpto)]
  tipo_fp <- paste0(est$departamento[fp_i], " → ", ifelse(is.na(orig), "ningún polígono", orig))
  tabla_fp <- sort(table(tipo_fp), decreasing = TRUE)
  fp_txt <- paste(sprintf("%s (%d)", names(tabla_fp), as.integer(tabla_fp)), collapse = "; ")

  # El caso de rangos solapados: todo se desplaza DESP grados en longitud,
  # lo que lleva la longitud media sobre la latitud media.
  DESP <- round(mean(xy[, 2]) - mean(xy[, 1]))
  xy_d <- xy; xy_d[, 1] <- xy_d[, 1] + DESP
  geom_d <- st_geometry(dptos) + c(DESP, 0); st_crs(geom_d) <- 4326
  caja_d <- CAJA + c(DESP, DESP, 0, 0)
  solapan <- function(cj) !(cj[2] < cj[3] || cj[4] < cj[1])
  if (solapan(CAJA) || !solapan(caja_d))
    stop("E3: la caja real solapa sus rangos, o la desplazada no")
  sucio_d <- invierte(xy_d)
  sd_caja <- regla_caja(sucio_d, caja_d)
  sd_dpto <- regla_dpto(sucio_d, geom_d)
  # las invertidas que la regla del departamento no ve: ¿caen en su propio departamento?
  fn_d <- which(!sd_dpto & verdad)
  fn_en_el_suyo <- all(dpto_de(sucio_d, geom_d)[fn_d] == declarado[fn_d])
  K <- list(real = list(caja = conf(s_caja), dpto = conf(s_dpto),
                        bien = c(bien_tras(sucio, s_caja, xy), bien_tras(sucio, s_dpto, xy))),
            desplazado = list(caja = conf(sd_caja), dpto = conf(sd_dpto),
                              bien = c(bien_tras(sucio_d, sd_caja, xy_d), bien_tras(sucio_d, sd_dpto, xy_d))))
  # Lo que la lectura afirma, medido.
  if (!(identical(K$real$caja, c(length(malas), 0L, 0L)) && K$real$dpto[1] == length(malas) &&
        K$real$dpto[2] > 0L))
    stop("E3: en el caso real la caja ya no acierta de pleno, o el departamento ya no da falsos positivos")
  if (!(K$desplazado$caja[1] == 0L && K$desplazado$dpto[1] > K$desplazado$dpto[3] &&
        K$desplazado$dpto[3] > 0L && fn_en_el_suyo))
    stop("E3: con los rangos solapados la caja ya no se calla del todo, o el departamento ya no ve la mayoría ",
         "y deja escapar las que caen en su propio departamento")
  if (K$desplazado$dpto[2] != K$real$dpto[2]) stop("E3: los falsos positivos cambian al desplazar, y la lectura dice que no")
  # (d) Una regla más fina, la del MUNICIPIO declarado (verificación de la T5.2, H1).
  # La lectura decía que las filas que se le escapan al departamento no las
  # distingue «ninguna regla geométrica»; el municipio las caza, y a cambio
  # hereda más desacuerdos de las fuentes: los nombres escritos de otra forma
  # y los puntos que caen fuera del polígono que declaran.
  normal_m <- function(x) tolower(chartr("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN", x))
  mun3 <- st_transform(muni, 4326)
  km3 <- paste(normal_m(est$municipio), normal_m(est$departamento), sep = "|")
  kp3 <- paste(normal_m(mun3$municipio), normal_m(mun3$departamento), sep = "|")
  sin_pol3 <- !(km3 %in% kp3)
  geom_m_d <- st_geometry(mun3) + c(DESP, 0); st_crs(geom_m_d) <- 4326
  regla_mun <- function(m, geom) {
    p <- st_sfc(lapply(seq_len(nrow(m)), function(i) st_point(m[i, ])), crs = 4326)
    i <- con_s2(FALSE, st_intersects(p, geom))
    !vapply(seq_along(i), function(k) any(kp3[i[[k]]] == km3[k]), logical(1))
  }
  sd_mun <- regla_mun(sucio_d, geom_m_d)
  K$desplazado$mun <- conf(sd_mun)
  K$desplazado$bien_mun <- bien_tras(sucio_d, sd_mun, xy_d)
  fp_nombre3 <- as.integer(sum(sd_mun & !verdad & sin_pol3))
  fp_fuera3 <- as.integer(sum(sd_mun & !verdad & !sin_pol3))
  caza3 <- as.integer(sum(sd_mun[fn_d]))
  # Reverificación de la T5.2 (O5): los FP «por el nombre» son casi todos variantes de
  # escritura. Cuenta los que tienen el punto en un municipio cuyo nombre, sin paréntesis
  # ni signos, contiene al declarado, está contenido en él o difiere en dos letras o menos
  # (Becerrill/Becerril, Tumaco/San Andrés de Tumaco, Bogotá/Bogotá, D.C.).
  limpia3 <- function(x) gsub("[^a-z ]", "", sub(" *\\(.*\\)", "", normal_m(x)))
  en_mun3 <- con_s2(FALSE, st_intersects(st_geometry(est), st_geometry(mun3)))
  variante3 <- vapply(seq_len(n), function(k) {
    if (!length(en_mun3[[k]])) return(FALSE)
    a <- limpia3(est$municipio[k]); b <- limpia3(mun3$municipio[en_mun3[[k]][1]])
    grepl(a, b, fixed = TRUE) || grepl(b, a, fixed = TRUE) || adist(a, b) <= 2
  }, logical(1))
  fp_variante3 <- as.integer(sum(sd_mun & !verdad & sin_pol3 & variante3))
  if (!(K$desplazado$mun[3] == 0L && caza3 == length(fn_d) && length(fn_d) > 0L &&
        K$desplazado$mun[2] > K$desplazado$dpto[2] && fp_nombre3 > 0L && fp_fuera3 > 0L &&
        fp_variante3 > fp_nombre3 / 2))
    stop("E3: la regla del municipio ya no caza todas las que se escapan al departamento, o ya no ",
         "señala más filas buenas que él, por nombre y por punto")
  tabla_fp_filas <- lapply(seq_along(tabla_fp), function(k)
    list(paso = sprintf("(b) Falsos positivos: %s", names(tabla_fp)[k]), valor = as.integer(tabla_fp[[k]])))
  pr <- function(k) r10(k[1] / (k[1] + k[2]))
  ex <- function(k) r10(k[1] / (k[1] + k[3]))

  E$e3 <- list(
    titulo = "Un archivo con el 12 % de las filas invertidas",
    modulos = c(8L),
    enunciado = paste(
      sprintf("Toma las %d estaciones del IDEAM (`taller1_estaciones.gpkg`, pasadas a EPSG:4326)", n),
      "e invierte la longitud y la latitud del 12 % de las filas, elegidas con",
      "`set.seed(2026)` y `sample()`. Olvida cuáles invertiste y señálalas con dos reglas:",
      "(a) la caja de Colombia (longitud de -82.0 a -66.5, latitud de -4.5 a 13.5); y (b) la",
      "del departamento declarado: una fila es sospechosa si su punto no cae en el polígono",
      "de `taller1_departamentos.gpkg` que lleva el nombre de su columna `departamento`",
      "(compara los nombres sin tildes ni mayúsculas, con s2 apagado). Para cada regla da los",
      "verdaderos positivos, los falsos positivos y los falsos negativos (VP, FP y FN), y cuántas",
      "filas quedan bien tras invertir las señaladas. ¿De dónde salen los falsos positivos de (b)?",
      sprintf("(c) Construye ahora un país en el que los dos rangos se solapen: suma %d° a todas", DESP),
      "las longitudes —de las estaciones, de los departamentos y de la caja— y repite (a) y",
      "(b). ¿Qué regla aguanta, y cuáles se le escapan? (d) En ese mismo país prueba una regla",
      "más fina, la del municipio declarado: con `cap2_municipios.gpkg`, una fila es sospechosa",
      "si su punto no cae en el polígono de su `municipio` y su `departamento` (compara sin",
      "tildes, eñes ni mayúsculas; si el nombre no está en la capa, también es sospechosa).",
      "¿Cuántas de las que se escapaban a (b) caza, y a qué precio?"),
    pista = paste(
      "Para desplazar un polígono basta sumarle un vector a la geometría:",
      sprintf("`st_geometry(x) + c(%d, 0)`, y volver a ponerle el CRS. Una fila invertida que la", DESP),
      "regla del departamento no ve tiene que caer, invertida, dentro de su propio",
      "departamento: compruébalo."),
    # Verificación de la T5.2 (H3): en el teléfono la tabla no parte sus celdas, y la de
    # los falsos positivos, en una sola, la llevaba a 1 115 px. Una fila por tipo.
    pasos = c(list(
      list(paso = "Filas totales", valor = as.integer(n)),
      list(paso = "Filas invertidas a propósito", valor = as.integer(length(malas))),
      list(paso = "(a) Caja: VP, FP y FN", valor = K$real$caja),
      list(paso = "(b) Departamento: VP, FP y FN", valor = K$real$dpto),
      list(paso = "Filas bien tras invertir las señaladas: caja y departamento", valor = K$real$bien)),
      tabla_fp_filas, list(
      list(paso = "(c) Desplazamiento en longitud (grados)", valor = as.integer(DESP)),
      list(paso = "(c) Caja, desplazada: VP, FP y FN", valor = K$desplazado$caja),
      list(paso = "(c) Departamento, desplazado: VP, FP y FN", valor = K$desplazado$dpto),
      list(paso = "(c) Filas bien tras invertir: caja y departamento", valor = K$desplazado$bien),
      list(paso = "(d) Municipio, desplazado: VP, FP y FN", valor = K$desplazado$mun),
      list(paso = "(d) Sus FP: nombre que no está en la capa, y punto fuera", valor = c(fp_nombre3, fp_fuera3)),
      list(paso = "(d) De las FN del departamento en (c), las que caza", valor = caza3),
      list(paso = "(d) Filas bien tras invertir las señaladas", valor = K$desplazado$bien_mun)
    )),
    solucion = list(
      n = as.integer(n), n_invertidas = as.integer(length(malas)),
      pct_invertidas = r10(100 * length(malas) / n),
      filas_invertidas = as.integer(malas),          # para que el auditor lo rehaga sin el generador de R
      caja = as.numeric(CAJA),
      real = list(caja = K$real$caja, departamento = K$real$dpto, bien = K$real$bien,
                  precision = c(pr(K$real$caja), pr(K$real$dpto)),
                  exhaustividad = c(ex(K$real$caja), ex(K$real$dpto))),
      falsos_positivos = list(n = length(fp_i), estacion = est$estacion[fp_i],
                              declarado = est$departamento[fp_i], cae_en = orig, resumen = fp_txt),
      desplazamiento_grados = as.integer(DESP),
      desplazado = list(caja = K$desplazado$caja, departamento = K$desplazado$dpto,
                        bien = K$desplazado$bien,
                        fn_caen_en_su_departamento = as.logical(fn_en_el_suyo),
                        municipio = K$desplazado$mun, bien_municipio = K$desplazado$bien_mun),
      municipio = list(sin_poligono = as.integer(sum(sin_pol3)), fp_nombre = fp_nombre3,
                       fp_fuera = fp_fuera3, caza_fn_departamento = caza3,
                       fp_nombre_variante = fp_variante3),
      # el porqué de la caja: invertir saca a Colombia de su caja SIEMPRE, porque
      # el intervalo de longitudes y el de latitudes no se solapan; desplazados, sí
      solapan_las_cajas = as.logical(solapan(CAJA)),
      solapan_desplazadas = as.logical(solapan(caja_d))
    ),
    lectura = paste(
      sprintf(paste("En el caso real la caja acierta de pleno: %d de %d, sin un falso positivo. Funciona",
                    "porque el intervalo de longitudes de Colombia y el de latitudes no se solapan, así",
                    "que invertir saca al punto de la caja sin excepción. La regla del departamento también",
                    "las ve todas, pero señala además %d filas que están bien, y ninguna es un error de"),
              K$real$caja[1], length(malas), K$real$dpto[2]),
      sprintf("coordenadas: la columna declara un departamento y la capa pone el punto en otro (%s).", fp_txt),
      "Una regla fina compara dos fuentes, y hereda los desacuerdos de las dos.",
      sprintf(paste("Con los rangos solapados, la caja se calla: %d verdaderos positivos y %d filas",
                    "invertidas que deja pasar, porque una fila invertida ya cae dentro de la caja. La del",
                    "departamento aguanta: ve %d de las %d, con los mismos %d falsos positivos, y deja",
                    "escapar %d que, invertidas, caen dentro de su propio departamento: esas son las",
                    "que la regla del departamento no distingue."),
              K$desplazado$caja[1], K$desplazado$caja[3], K$desplazado$dpto[1], length(malas),
              K$desplazado$dpto[2], K$desplazado$dpto[3]),
      sprintf(paste("Una más fina, la del municipio declarado, las caza: %d de %d, y ninguna invertida",
                    "se le escapa. Pero señala %d filas que están bien. En %d, el municipio que",
                    "declaran no aparece con ese nombre en la capa: %d de ellas son variantes de",
                    "escritura cuyo punto cae en el municipio del nombre parecido, un coste del cotejo",
                    "por cadena que una tabla de equivalencias quitaría. Y en %d, su punto cae fuera",
                    "del polígono que declara: ese es el precio de la finura, porque cuanto más fina la",
                    "regla, más desacuerdos de las fuentes hereda. A la regla del municipio solo se le",
                    "escaparía una fila que, invertida, cayera dentro de su propio municipio; aquí no hay",
                    "ninguna, pero nada impide que la haya. Cada regla tiene su escala, y lo que cae por",
                    "debajo de ella solo lo para la fuente: que el archivo declare el orden de las",
                    "columnas y que alguien lo lea."),
              caza3, length(fn_d), K$desplazado$mun[2], fp_nombre3, fp_variante3, fp_fuera3))
  )

  # -------------------------------------------------------------------
  # E4 · El vecino más próximo aguanta; el umbral, no
  #
  # También hubo que rehacerlo: preguntado solo por el vecino más
  # próximo, el resultado sobre Colombia era CERO —cerca del ecuador un
  # grado de longitud mide casi lo mismo que uno de latitud y el orden no
  # se altera—. El cero no se esconde: se convierte en la mitad del
  # ejercicio, porque el contraste con el umbral, que sí falla, es la
  # lección. Y el umbral no es un ejemplo de laboratorio: es lo que hace
  # `dnearneigh()` sobre una matriz de coordenadas con `longlat = FALSE`.
  #
  # LA LECTURA EXPLICABA MAL SU PROPIO RESULTADO (ronda 1 del capítulo 2,
  # 2026-12-03). Decía que el umbral falla porque los pares «que caen cerca
  # del corte» cambian de lado con que la distancia se mueva «un 0.3 %», y
  # que un grado de longitud mide «el 99.67 %» de uno de latitud: las dos
  # cifras escritas a mano, y la segunda de la ESFERA (sobre el elipsoide,
  # a esta latitud, el de longitud es el más largo). Lo que falla es la
  # constante: 111.32 km por grado queda por encima de lo que mide un grado
  # en cualquier par, así que el umbral en grados se queda corto SIEMPRE.
  # Todo eso se mide ahora aquí, y el guion para si deja de ser verdad.
  # -------------------------------------------------------------------
  message("  E4 · el vecino aguanta, el umbral no")
  D_grad <- as.matrix(dist(xy))                       # euclídea SOBRE GRADOS
  # OJO: st_distance devuelve una matriz CON UNIDADES, y comparar eso con
  # un número pelado aborta. Se le quitan a propósito y no por descuido.
  D_real <- matrix(as.numeric(con_s2(FALSE, st_distance(est))), nrow = n)
  diag(D_grad) <- Inf; diag(D_real) <- Inf
  v_grad <- apply(D_grad, 1, which.min)
  v_real <- apply(D_real, 1, which.min)
  cambian <- v_grad != v_real

  UMBRALES <- c(25, 50, 100, 200)
  arriba <- upper.tri(D_real)
  KM_GRADO <- 111.32
  # km por grado de cada par: lo que de verdad «mide un grado» entre dos estaciones
  km_grado_par <- (D_real[arriba] / 1000) / D_grad[arriba]
  km_grado_med <- stats::median(km_grado_par)
  # La geodésica que sale SIN apagar s2 (la esfera): otra cuenta de discrepancias.
  D_esf <- matrix(as.numeric(con_s2(TRUE, st_distance(est))), nrow = n)
  umb <- lapply(UMBRALES, function(km) {
    ug <- D_grad[arriba] <= km / KM_GRADO
    ur <- D_real[arriba] <= km * 1000
    ug_med <- D_grad[arriba] <= km / km_grado_med
    list(umbral_km = km,
         pares_grados = as.integer(sum(ug)), pares_geodesica = as.integer(sum(ur)),
         discrepan = as.integer(sum(ug != ur)),
         pct_discrepan = r10(100 * mean(ug != ur)),
         pct_sobre_los_vecinos = r10(100 * sum(ug != ur) / sum(ur)),
         # el sentido: [vecinos por la geodésica que el umbral en grados deja fuera, los que mete de más]
         sentido = as.integer(c(sum(!ug & ur), sum(ug & !ur))),
         # otras dos cuentas de discrepancias: [convirtiendo con la razón mediana de los
         # propios pares, contra la esfera —lo que da st_distance si no se apaga s2—]
         variantes = as.integer(c(sum(ug_med != ur), sum(ug != (D_esf[arriba] <= km * 1000)))))
  })
  # La anisotropía, sobre el elipsoide y a la latitud media del dato: lo que
  # mide un grado de longitud entre lo que mide uno de latitud.
  pt4 <- function(lo, la) st_sfc(st_point(c(lo, la)), crs = 4326)
  la4 <- mean(xy[, 2]); lo4 <- mean(xy[, 1])
  grado_lon_km <- dist_elip(pt4(lo4 - 0.5, la4), pt4(lo4 + 0.5, la4)) / 1000
  grado_lat_km <- dist_elip(pt4(lo4, la4 - 0.5), pt4(lo4, la4 + 0.5)) / 1000
  if (!(max(km_grado_par) < KM_GRADO))
    stop("E4: algún par mide más de 111.32 km por grado, y la lectura dice que ninguno")
  if (!all(vapply(umb, function(u) u$sentido[2] == 0L, logical(1))))
    stop("E4: el umbral en grados ya no se queda corto siempre (hay pares de más), y la lectura lo afirma")
  if (!(umb[[4]]$variantes[1] < umb[[4]]$discrepan / 2))
    stop("E4: convertir con la razón mediana ya no quita más de la mitad de las discrepancias a 200 km")
  if (!(abs(grado_lon_km / grado_lat_km - 1) < 0.01))
    stop("E4: a la latitud media el grado de longitud ya no mide casi lo mismo que el de latitud")
  # Y que el umbral en grados ES lo que hace dnearneigh() con una matriz de
  # coordenadas y longlat = FALSE: se construye el grafo y se cuentan sus pares.
  nb_g <- suppressWarnings(spdep::dnearneigh(xy, 0, UMBRALES[4] / KM_GRADO, longlat = FALSE))
  if (sum(spdep::card(nb_g)) / 2 != umb[[4]]$pares_grados)
    stop("E4: dnearneigh(coords, longlat = FALSE) ya no da los mismos pares que el umbral en grados")

  E$e4 <- list(
    titulo = "El vecino más próximo aguanta; el umbral de vecindad, no",
    modulos = c(2L, 6L),
    enunciado = paste(
      "Para las 361 estaciones del IDEAM calcula dos matrices de",
      "distancias: la euclídea sobre las columnas de longitud y latitud,",
      "y la geodésica sobre el elipsoide, con `sf_use_s2(FALSE)` y",
      "`st_distance`. Primero: ¿a cuántas estaciones les cambia el vecino",
      "MÁS PRÓXIMO? Segundo: define vecindad por umbral a 25, 50, 100 y",
      "200 km: en un caso con la distancia en grados y el umbral pasado a",
      "grados como `km/111.32` —esa distancia en unidades de coordenada es",
      "la que usa `spdep::dnearneigh` sobre una matriz de coordenadas con",
      "`longlat = FALSE`— y en el otro en metros, y cuenta en cuántos PARES",
      "discrepan las dos definiciones y en qué sentido. Explica por qué",
      "los dos resultados son tan distintos."),
    pista = paste(
      "`as.matrix(dist(coordenadas))` da la euclídea sobre grados. Para no contar dos veces cada",
      "par ni a cada estación consigo misma, quédate con `upper.tri()`. Y mira el cociente entre",
      "la distancia en km y la distancia en grados de cada par: ¿cuánto mide de verdad un grado?"),
    pasos = list(
      list(paso = "Estaciones", valor = as.integer(n)),
      list(paso = "Pares de estaciones", valor = as.integer(sum(arriba))),
      list(paso = "Estaciones a las que les cambia el vecino más próximo",
           valor = as.integer(sum(cambian))),
      list(paso = "Correlación entre las dos matrices de distancia",
           valor = r10(cor(D_grad[arriba], D_real[arriba]))),
      list(paso = "Pares que discrepan con umbral de 25 km",
           valor = as.integer(umb[[1]]$discrepan)),
      list(paso = "Pares que discrepan con umbral de 200 km",
           valor = as.integer(umb[[4]]$discrepan)),
      list(paso = "Y eso, sobre los pares que SÍ son vecinos a 200 km (%)",
           valor = r10(umb[[4]]$pct_sobre_los_vecinos)),
      list(paso = "A 200 km: vecinos que el umbral en grados deja fuera, y que mete de más",
           valor = umb[[4]]$sentido),
      list(paso = "Kilómetros por grado entre los pares: mínimo, mediana y máximo",
           valor = r10(c(min(km_grado_par), km_grado_med, max(km_grado_par)))),
      list(paso = "Pares que discrepan a 200 km si se convierte con esa mediana",
           valor = umb[[4]]$variantes[1]),
      list(paso = "Un grado de longitud entre uno de latitud, a la latitud media",
           valor = r10(grado_lon_km / grado_lat_km))
    ),
    solucion = list(
      n = as.integer(n), n_pares = as.integer(sum(arriba)),
      n_cambia_vecino = as.integer(sum(cambian)),
      pct_cambia_vecino = r10(100 * mean(cambian)),
      corr_grados_metros = r10(cor(D_grad[arriba], D_real[arriba])),
      umbrales = umb,
      # el porqué, medido y no afirmado: el grado de longitud a la
      # latitud media del dato, en fracción del de latitud, SOBRE EL
      # ELIPSOIDE (hasta el 2026-12-03 era cos φ, que es la esfera)
      anisotropia = r10(grado_lon_km / grado_lat_km),
      lat_media = r10(mean(xy[, 2])),
      grado_km = list(longitud = r10(grado_lon_km), latitud = r10(grado_lat_km)),
      # km por grado entre los pares, y la constante de la conversión
      km_por_grado = list(conversion = KM_GRADO, rango = r10(range(km_grado_par)),
                          mediana = r10(km_grado_med),
                          # cuánto se pasa la conversión con 111.32, en mediana (%)
                          exceso_pct_med = r10(100 * (KM_GRADO / km_grado_med - 1))),
      umbral_siempre_corto = as.logical(all(vapply(umb, function(u) u$sentido[2] == 0L, logical(1)))),
      # y la lectura, recalculada
      vecino_intacto = as.logical(sum(cambian) == 0),
      umbral_falla = as.logical(any(vapply(umb, function(u) u$discrepan > 0, logical(1))))
    ),
    lectura = paste(
      "El vecino más próximo no cambia para ninguna estación, y el umbral",
      sprintf("discrepa en %d pares a 200 km. Las dos cosas salen del mismo dato",
              umb[[4]]$discrepan),
      "y no se contradicen. El vecino más próximo es una pregunta de ORDEN:",
      "sobrevive a cualquier deformación que no altere el ranking, y a la",
      sprintf("latitud media de las estaciones (%.2f°) un grado de longitud mide", la4),
      sprintf("%.4f veces uno de latitud sobre el elipsoide: el plano de los grados",
              grado_lon_km / grado_lat_km),
      "casi no está deformado, y el orden aguanta. El umbral es una pregunta",
      "de MAGNITUD, y ahí lo que falla es la constante de la conversión.",
      sprintf("Entre los %s pares, un grado mide de %.2f a %.2f km, con mediana",
              mil(sum(arriba)), min(km_grado_par), max(km_grado_par)),
      sprintf("%.2f: los 111.32 km del ecuador quedan por encima de todos. El", km_grado_med),
      "umbral en grados se queda entonces corto siempre: en los cuatro",
      "cortes, todos los pares que discrepan son vecinos por la geodésica",
      "que el umbral en grados deja fuera, y ninguno al revés. Es un sesgo",
      "de escala, no ruido alrededor del corte, y crece con el umbral porque",
      "cuanto más lejos está el corte más pares hay cerca de él. Convirtiendo",
      sprintf("con la mediana de los propios datos, las discrepancias a 200 km bajan a %d.",
              umb[[4]]$variantes[1]),
      "Por eso una definición de vecindad por distancia es más frágil que",
      "una por k vecinos, y por eso la distancia tiene que ir en metros.",
      "Es la decisión que abre el capítulo 6: `dnearneigh` contra `knearneigh`",
      "no es cuestión de gusto.")
  )

  # -------------------------------------------------------------------
  # E5 · ¿Cuánto error posicional se puede tolerar?
  #
  # Es el módulo 9 puesto del revés: en vez de «mira lo que pasa con
  # 150 m», el estudiante fija el requisito y tiene que despejar la
  # tolerancia. Es la forma en que la pregunta aparece en el trabajo real.
  # -------------------------------------------------------------------
  message("  E5 · la tolerancia posicional")
  cole <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)          # R3 · T3.3: lo que descarga
  loc <- st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE)     # el estudiante
  xyc <- st_coordinates(cole)
  verdad_loc <- st_join(cole["dane_sede"], loc["cod_loca"], join = st_within)$cod_loca
  tasa_para <- function(sigma, nrep = 40L) {
    mean(vapply(seq_len(nrep), function(k) {
      p <- st_as_sf(data.frame(x = xyc[, 1] + rnorm(nrow(xyc), 0, sigma),
                               y = xyc[, 2] + rnorm(nrow(xyc), 0, sigma)),
                    coords = c("x", "y"), crs = st_crs(cole))
      nv <- st_join(p, loc["cod_loca"], join = st_within)$cod_loca
      mean((is.na(verdad_loc) != is.na(nv)) |
             (!is.na(verdad_loc) & !is.na(nv) & verdad_loc != nv))
    }, numeric(1)))
  }
  set.seed(SEMILLA)
  OBJETIVO <- 0.01                       # como mucho el 1 % mal asignado
  rejilla <- c(10, 25, 50, 75, 100, 150, 250)
  tasas <- vapply(rejilla, tasa_para, numeric(1))
  # bisección entre el último que cumple y el primero que no
  lo <- max(rejilla[tasas <= OBJETIVO]); hi <- min(rejilla[tasas > OBJETIVO])
  for (i in 1:8) {
    mid <- (lo + hi) / 2
    if (tasa_para(mid) <= OBJETIVO) lo <- mid else hi <- mid
  }
  sigma_max <- lo

  # LA BISECCIÓN AFINA MÁS DE LO QUE EL RUIDO DEJA VER (2026-09-23). La
  # solución publicaba 52.1484375 m como «sigma máximo admisible», y la tasa
  # medida ahí con 100 réplicas daba 1.0036 %: por encima del requisito que
  # el propio sigma debía cumplir. No era un error de la bisección sino de
  # lectura. Cada tasa del barrido lleva el error de Monte Carlo de sus 40
  # réplicas, y ocho pasos de bisección bajan el intervalo a 0.1 m, muy por
  # debajo de lo que ese error resuelve. Medido: repetida la bisección
  # entera con 12 semillas, el sigma despejado va de 49.9 a 53.5 m, con
  # desviación 1.28; el error que se calcula aquí abajo da 1.3.
  #   · el error de cada tasa sale de 400 réplicas sueltas en sigma_max:
  #     su desviación entre raíz de 40 es la de una tasa del barrido;
  #   · la pendiente, de los dos nodos del barrido que encierran sigma_max;
  #   · el error del sigma es el primero entre la segunda: lo que se mueve
  #     el cruce cuando la tasa se mueve un error.
  # Y si el 1 % es un límite duro, se deja un margen de K_PRUDENCIA errores.
  K_PRUDENCIA <- 2
  rep_max <- vapply(seq_len(400L), function(k) tasa_para(sigma_max, nrep = 1L), numeric(1))
  ee_40 <- sd(rep_max) / sqrt(40)
  ee_400 <- sd(rep_max) / sqrt(400)
  i_lo <- max(which(rejilla <= sigma_max))
  pendiente <- (tasas[i_lo + 1L] - tasas[i_lo]) / (rejilla[i_lo + 1L] - rejilla[i_lo])
  ee_sigma <- ee_40 / pendiente
  if (!(hi - lo < ee_sigma))
    stop("E5: la bisección ya no afina por debajo del error de Monte Carlo del sigma, ",
         "y la lectura dice que sí")
  if (abs(mean(rep_max) - OBJETIVO) > 2 * ee_400)
    stop(sprintf("E5: con 400 réplicas la tasa en sigma_max es %.4f %%, a más de dos errores del 1 %%: ",
                 100 * mean(rep_max)), "la lectura dice que cae a un lado u otro según la semilla")
  sigma_prudente <- floor(sigma_max - K_PRUDENCIA * ee_sigma)
  # R5 · T5.2 (C2-16): la pregunta «¿qué precisión de geocodificación estás
  # exigiendo?» se contesta también en DECIMALES DE COORDENADA, que es como
  # llega un archivo. Antes se calculaba `decimales_equivalentes` (un
  # logaritmo) y no se publicaba. Ahora se MIDE: las coordenadas se redondean
  # en lon/lat a 2, 3 y 4 decimales y se cuenta cuántas sedes cambian de
  # localidad. Son las cifras que el módulo 9 publica (`posicional.redondeos`),
  # y se exige que coincidan.
  xyll <- st_coordinates(st_transform(cole, 4326))
  DEC5 <- c(2L, 3L, 4L)
  tasa_red <- vapply(DEC5, function(d) {
    p <- st_transform(st_as_sf(data.frame(x = round(xyll[, 1], d), y = round(xyll[, 2], d)),
                               coords = c("x", "y"), crs = 4326), st_crs(cole))
    nv <- st_join(p, loc["cod_loca"], join = st_within)$cod_loca
    100 * mean((is.na(verdad_loc) != is.na(nv)) |
                 (!is.na(verdad_loc) & !is.na(nv) & verdad_loc != nv))
  }, numeric(1))
  red9 <- jsonlite::fromJSON(file.path(SALIDAS, "cap2_datos.json"))$posicional$redondeos
  if (!all(abs(tasa_red - red9$pct_cambian[match(DEC5, red9$decimales)]) < 1e-8))
    stop("E5: el redondeo ya no da las tasas que publica el módulo 9")
  dec_cumple <- min(DEC5[tasa_red <= 100 * OBJETIVO])
  if (!(dec_cumple == 3L && tasa_red[DEC5 == 2L] > 100 * OBJETIVO))
    stop("E5: ya no son tres decimales los que cumplen el 1 % y dos los que no, y la lectura lo afirma")
  desp3 <- red9$desplaz_med_m[red9$decimales == 3L]
  # «solo las dos primeras cifras son del dato»: un sigma de dos cifras
  # enteras y un error del orden del metro.
  if (!(sigma_max >= 10 && sigma_max < 100 && ee_sigma >= 0.5 && ee_sigma < 5))
    stop(sprintf("E5: sigma %.2f m con error %.2f m: la lectura dice que solo sus dos primeras cifras son del dato",
                 sigma_max, ee_sigma))

  E$e5 <- list(
    titulo = "Un requisito, y la tolerancia que implica",
    modulos = c(9L),
    enunciado = paste(
      "El requisito del proyecto es: «como mucho el 1 % de las sedes",
      "puede quedar asignado a una localidad que no es la suya». Con las",
      sprintf("%s sedes de Bogotá y las %d localidades, añade a las", mil(nrow(cole)), nrow(loc)),
      "coordenadas un ruido gaussiano isótropo de desviación sigma metros",
      "y estima, promediando 40 realizaciones, la proporción de sedes que",
      "cambian de localidad. Barre sigma y despeja el mayor valor que",
      "cumple el requisito. ¿Qué precisión de geocodificación estás",
      "exigiendo, entonces? Tradúcela a decimales de coordenada: redondea la",
      "longitud y la latitud de las sedes a 2, 3 y 4 decimales y mide qué",
      "proporción cambia de localidad."),
    pista = paste(
      "`st_join(puntos, localidades, join = st_within)` asigna la localidad; una sede que el",
      "ruido saca de todas las localidades también cuenta como mal asignada. Cada tasa del",
      "barrido lleva su error de Monte Carlo: antes de afinar sigma, mira cuánto se mueve la",
      "tasa al repetirla."),
    pasos = list(
      list(paso = "Sedes", valor = as.integer(nrow(cole))),
      list(paso = "Localidades", valor = as.integer(nrow(loc))),
      list(paso = "Sigma barridos (m)", valor = rejilla),
      list(paso = "Tasa de reasignación en cada uno (%)", valor = r10(100 * tasas), decimales = 2L),
      list(paso = "Objetivo", valor = "1 % de reasignación"),
      list(paso = "Sigma donde se detiene la bisección (m)", valor = r10(sigma_max)),
      list(paso = "Tasa en ese sigma, con 400 réplicas (%)", valor = r10(100 * mean(rep_max)), decimales = 2L),
      list(paso = "Error de Monte Carlo de cada tasa del barrido, con 40 réplicas (puntos)",
           valor = r10(100 * ee_40)),
      list(paso = sprintf("Lo que sube la tasa por metro entre %d y %d m (puntos)",
                          rejilla[i_lo], rejilla[i_lo + 1L]),
           valor = r10(100 * pendiente)),
      list(paso = "Error de Monte Carlo del sigma: el error de la tasa entre la pendiente (m)",
           valor = r10(ee_sigma)),
      list(paso = "Sigma máximo admisible (m)",
           valor = sprintf("unos %d; %d si el 1 %% es un límite duro",
                           as.integer(round(sigma_max)), as.integer(sigma_prudente))),
      list(paso = "Redondeando a 2, 3 y 4 decimales: sedes en otra localidad (%)",
           valor = r10(tasa_red)),
      list(paso = "Decimales de coordenada que cumplen el requisito, como mínimo",
           valor = as.integer(dec_cumple))
    ),
    solucion = list(
      n_sedes = nrow(cole), n_localidades = nrow(loc),
      objetivo_pct = 1,
      sigma_barrido_m = rejilla, tasa_pct = r10(100 * tasas),
      sigma_max_m = r10(sigma_max),
      tasa_en_sigma_max_pct = r10(100 * mean(rep_max)), n_replicas_control = 400L,
      ee_tasa_40_pp = r10(100 * ee_40), ee_tasa_400_pp = r10(100 * ee_400),
      pendiente_pp_por_m = r10(100 * pendiente),
      ee_sigma_m = r10(ee_sigma), ancho_biseccion_m = r10(hi - lo),
      sigma_redondeado_m = as.integer(round(sigma_max)),
      k_prudencia = K_PRUDENCIA, sigma_prudente_m = as.integer(sigma_prudente),
      # traducido a decimales de coordenada geográfica, MEDIDO redondeando
      redondeo = list(decimales = DEC5, tasa_pct = r10(tasa_red), decimales_que_cumplen = dec_cumple,
                      desplaz_med_3_m = r10(desp3)),
      n_replicas = 40L
    ),
    lectura = paste(
      sprintf(paste(
        "El requisito «1 %% mal asignado» se traduce en una tolerancia de",
        "unas pocas decenas de metros, unos %d, que es MÁS EXIGENTE de lo que",
        "suena. La bisección se detiene en %.5f m, pero de esas cifras",
        "solo las dos primeras son del dato. Con 40 réplicas cada tasa del",
        "barrido lleva un error de Monte Carlo de %.3f puntos",
        "y cerca del 1 %% la tasa sube %.4f puntos por metro, así",
        "que el sigma despejado se mueve del orden de %.1f m de una semilla a",
        "otra. La bisección afina hasta %.3f m, por debajo de lo que el ruido",
        "deja ver. Por lo mismo, la tasa medida en ese sigma con 400",
        "réplicas, %.3f %%, está pegada al 1 %% y cae a un lado u otro según la",
        "semilla. Si el requisito es un límite duro, lo prudente es dejar %d",
        "errores de margen: %d m."),
        as.integer(round(sigma_max)), sigma_max, 100 * ee_40, 100 * pendiente,
        ee_sigma, hi - lo, 100 * mean(rep_max), as.integer(K_PRUDENCIA),
        as.integer(sigma_prudente)),
      sprintf(paste(
        "En decimales de coordenada, que es como suele llegar un archivo, el requisito pide %d:",
        "redondear a %d mueve las sedes %s m de media y deja el %s %% en otra localidad, y",
        "redondear a %d deja el %s %%. La curva del módulo 9 dibuja la línea del 1 %% de este",
        "ejercicio, y el cruce se lee allí."),
        dec_cumple, dec_cumple, formatC(desp3, format = "f", digits = 1),
        formatC(tasa_red[DEC5 == dec_cumple], format = "f", digits = 5), dec_cumple - 1L,
        formatC(tasa_red[DEC5 == dec_cumple - 1L], format = "f", digits = 5)),
      "Ese es el valor del ejercicio: los requisitos se",
      "escriben en unidades de resultado («1 % mal asignado») y las",
      "fuentes se describen en unidades de posición (metros de error, decimales",
      "de coordenada), y traducir de unas a otras es trabajo, no intuición. La",
      "traducción además no es universal: depende de la GEOMETRÍA de las",
      "unidades, así que el mismo requisito sobre municipios grandes",
      "toleraría un error mucho mayor. Es la contracara del sesgo del",
      "módulo 9.")
  )

  # =====================================================================
  # R5 · T5.2 — SEIS EJERCICIOS NUEVOS, uno por módulo sin práctica
  #
  # El plan pide práctica para los módulos 3, 5, 6, 7, 10 y 11. Van en el
  # orden de los módulos y a continuación de los cinco que ya había, porque
  # la prosa de los módulos y las retroalimentaciones del cuestionario citan
  # el ejercicio 1, el 3, el 4 y el 5 por su número. Cada uno lee solo el
  # extracto publicado y lleva `modulos`, que el ensamblador imprime.
  # =====================================================================

  # -------------------------------------------------------------------
  # E6 · El datum que mueve y el que no (módulos 1 y 5; X6)
  # -------------------------------------------------------------------
  message("  E6 · el datum que mueve y el que no")
  reetiqueta <- function(destino) {
    b <- st_transform(st_geometry(est), destino)
    st_set_crs(st_set_crs(b, NA), 4326)      # se leen como si fueran WGS84
  }
  d4218 <- dist_elip(st_geometry(est), reetiqueta(4218))
  d4686 <- dist_elip(st_geometry(est), reetiqueta(4686))
  dpto_en <- function(g) {
    i <- con_s2(FALSE, st_intersects(g, st_geometry(dptos)))
    vapply(i, function(z) if (length(z)) dptos$shapeName[z[1]] else NA_character_, "")
  }
  antes6 <- dpto_en(st_geometry(est)); despues6 <- dpto_en(reetiqueta(4218))
  cambia6 <- which(xor(is.na(antes6), is.na(despues6)) |
                     (!is.na(antes6) & !is.na(despues6) & antes6 != despues6))
  al_mar6 <- sum(is.na(despues6[cambia6]) & !is.na(antes6[cambia6]))
  entran6 <- sum(!is.na(despues6[cambia6]) & is.na(antes6[cambia6]))
  fuera_antes6 <- sum(is.na(antes6))
  # D6: lo que el ejercicio afirma de PROJ. 4218 es otro datum y mueve
  # cientos de metros; 4686 es MAGNA-SIRGAS, que PROJ une a WGS84 con una
  # transformación nula (la operación que el módulo 5 publica).
  if (!(min(d4218) > 100 && max(d4686) < 1e-6))
    stop("E6: 4218 ya no mueve cientos de metros, o 4686 ya no deja las estaciones donde estaban")
  i_min6 <- which.min(d4218); i_max6 <- which.max(d4218)
  # Reverificación (O9): el departamento con el nombre de la capa, el mismo de las filas (c).
  donde <- function(i) sprintf("%s (%s)", est$estacion[i],
                               if (is.na(antes6[i])) est$departamento[i] else antes6[i])
  # Verificación de la T5.2 (H3): las seis en una celda llevaban la tabla a 2 167 px en
  # el teléfono. Una fila por estación, con lo que le pasa.
  cambia_filas <- lapply(cambia6, function(i) list(
    paso = sprintf("(c) %s", est$estacion[i]),
    valor = if (is.na(despues6[i])) sprintf("sale de %s", antes6[i])
            else if (is.na(antes6[i])) sprintf("entra en %s", despues6[i])
            else sprintf("%s → %s", antes6[i], despues6[i])))
  E$e6 <- list(
    titulo = "El datum que mueve y el que no",
    modulos = c(1L, 5L),
    enunciado = paste(
      sprintf("Las %d estaciones de `taller1_estaciones.gpkg` están en MAGNA-SIRGAS. Simula el", n),
      "error de un archivo viejo: pásalas a EPSG:4326, transfórmalas a EPSG:4218 (el datum",
      "Bogotá 1975) y ponles la etiqueta 4326 sin transformar, con `st_set_crs` (vaciándola",
      "antes con `NA`). (a) ¿Cuánto se mueve cada estación sobre el elipsoide: media, mínimo",
      "y máximo, y cuáles son la que menos y la que más? (b) Repite con EPSG:4686, el",
      "MAGNA-SIRGAS geográfico. ¿Qué cambia, y por qué? (c) Con `taller1_departamentos.gpkg`,",
      "¿a cuántas estaciones les cambia el departamento por el error de (a), contando las que",
      "salen de todo polígono o entran en uno?"),
    pista = paste(
      "El desplazamiento es la distancia, con `sf_use_s2(FALSE)`, entre cada estación y su",
      "copia mal etiquetada: `st_distance(a, b, by_element = TRUE)`. En (c), un punto que no",
      "cae en ningún polígono devuelve una lista vacía en `st_intersects`."),
    pasos = c(list(
      list(paso = "Estaciones", valor = as.integer(n)),
      list(paso = "(a) Desplazamiento con 4218: medio, mínimo y máximo (m)",
           valor = r10(c(mean(d4218), min(d4218), max(d4218)))),
      list(paso = "(a) La que menos se mueve", valor = est$estacion[i_min6]),
      list(paso = "(a) La que más se mueve", valor = est$estacion[i_max6]),
      list(paso = "(b) Desplazamiento máximo con 4686 (m)", valor = r10(max(d4686))),
      list(paso = "Estaciones que ya caen fuera de todo polígono sin el error",
           valor = as.integer(fuera_antes6)),
      list(paso = "(c) Estaciones a las que el error les cambia el polígono",
           valor = as.integer(length(cambia6))),
      list(paso = "(c) De ellas, las que salen de todo polígono y las que entran en uno",
           valor = as.integer(c(al_mar6, entran6)))),
      cambia_filas),
    solucion = list(
      n = as.integer(n),
      d4218_m = list(media = r10(mean(d4218)), min = r10(min(d4218)), max = r10(max(d4218)),
                     estacion_min = est$estacion[i_min6], estacion_max = est$estacion[i_max6],
                     dpto_min = est$departamento[i_min6], dpto_max = est$departamento[i_max6]),
      d4686_max_m = r10(max(d4686)),
      fuera_antes = as.integer(fuera_antes6),
      cambian = list(n = as.integer(length(cambia6)), fuera = as.integer(al_mar6),
                     entran = as.integer(entran6),
                     estacion = est$estacion[cambia6], antes = antes6[cambia6],
                     despues = despues6[cambia6])
    ),
    lectura = paste(
      sprintf(paste("Leer coordenadas de Bogotá 1975 como si fueran WGS84 mueve cada estación entre",
                    "%s y %s m, %s de media: la operación es legal y el número es plausible. El desplazamiento no es uniforme, porque la transformación cambia con el",
                    "lugar (módulo 1): la que menos se mueve es %s y la que más, %s."),
              f5(min(d4218)), f5(max(d4218)), f5(mean(d4218)), donde(i_min6), donde(i_max6)),
      sprintf(paste("Con 4686 el desplazamiento máximo es de %s m: son dos datums, pero la",
                    "transformación que PROJ tiene entre MAGNA-SIRGAS y WGS84 es la operación nula,",
                    "porque el registro los da por coincidentes dentro de su exactitud declarada",
                    "(módulo 5), y la etiqueta equivocada no mueve nada. Equivocarse de",
                    "etiqueta solo cuesta cuando las dos etiquetas son datums distintos (módulo 5)."),
              f5(max(d4686))),
      sprintf(paste("Y el error de (a) cambia el resultado de una operación, no solo una coordenada:",
                    "a %d estaciones les cambia el polígono en que caen: %d salen de todo polígono,",
                    "%d entran en uno y las demás pasan a otro departamento. Son estaciones cerca de",
                    "un límite o de la costa, y en un conteo por departamento ya serían otro número."),
              length(cambia6), al_mar6, entran6))
  )

  # -------------------------------------------------------------------
  # E7 · Escala frente a anisotropía (módulos 2 y 6; X5)
  #
  # Sobre las sedes de Bogotá, el vecino más próximo con cuatro medidas de
  # distancia, contra el elipsoide. Un error de ESCALA igual en todas las
  # direcciones no cambia ningún orden; uno que distingue direcciones
  # (anisótropo) cambia los vecinos casi empatados.
  # -------------------------------------------------------------------
  message("  E7 · escala frente a anisotropía")
  sedes7 <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
  ll7 <- st_transform(sedes7, 4326)
  n7 <- nrow(sedes7)
  mat <- function(x) { m <- matrix(as.numeric(x), n7); diag(m) <- Inf; m }
  M7 <- list(elipsoide = mat(con_s2(FALSE, st_distance(ll7))),
             esfera = mat(con_s2(TRUE, st_distance(ll7))),
             epsg9377 = mat(st_distance(st_transform(sedes7, 9377))),
             grados = mat(as.matrix(dist(st_coordinates(ll7)))))
  vec <- lapply(M7, function(m) apply(m, 1, which.min))
  dvec <- vapply(names(M7), function(k) mean(M7[[k]][cbind(seq_len(n7), vec[[k]])]), numeric(1))
  dvec["grados"] <- dvec["grados"] * 111320
  cambian7 <- vapply(vec[-1], function(v) sum(v != vec$elipsoide), integer(1))
  # La anisotropía de cada medida frente al elipsoide, a la latitud media de
  # las sedes: lo que mide un tramo este-oeste entre lo que mide uno norte-sur,
  # dividido por lo mismo sobre el elipsoide.
  c7 <- colMeans(st_coordinates(ll7)); h <- 0.01
  tramo <- function(dx, dy) st_sfc(st_point(c7), st_point(c7 + c(dx, dy)), crs = 4326)
  mide <- list(
    elipsoide = function(t) con_s2(FALSE, as.numeric(st_distance(t[1], t[2]))),
    esfera = function(t) con_s2(TRUE, as.numeric(st_distance(t[1], t[2]))),
    epsg9377 = function(t) as.numeric(st_distance(st_transform(t, 9377)[1], st_transform(t, 9377)[2])),
    grados = function(t) sqrt(sum((st_coordinates(t)[2, ] - st_coordinates(t)[1, ])^2)))
  eo_ns <- vapply(mide, function(f) f(tramo(h, 0)) / f(tramo(0, h)), numeric(1))
  aniso <- eo_ns[-1] / eo_ns["elipsoide"]
  # en las sedes que cambian, cuánto más lejos está el vecino elegido que el verdadero
  hueco <- unlist(lapply(names(vec)[-1], function(k) {
    i <- which(vec[[k]] != vec$elipsoide)
    M7$elipsoide[cbind(i, vec[[k]][i])] / M7$elipsoide[cbind(i, vec$elipsoide[i])] - 1
  }))
  en_cero <- sum(M7$elipsoide[cbind(seq_len(n7), vec$elipsoide)] == 0)
  # Lo que la lectura afirma, medido: la conforme (9377) no cambia ningún
  # vecino y es la única casi isótropa; las otras dos cambian alguno; y todo
  # cambio es un casi empate, con un hueco menor que la anisotropía mayor.
  if (!(cambian7["epsg9377"] == 0L && all(cambian7[c("esfera", "grados")] > 0L)))
    stop("E7: 9377 cambia algún vecino, o la esfera o los grados ya no cambian ninguno")
  if (!(abs(aniso["epsg9377"] - 1) < 1e-4 && all(abs(aniso[c("esfera", "grados")] - 1) > 1e-3)))
    stop("E7: 9377 ya no es casi isótropo frente al elipsoide, o la esfera o los grados sí lo son")
  if (!(max(hueco) < max(abs(aniso - 1))))
    stop("E7: algún vecino cambiado no es un casi empate más estrecho que la anisotropía")
  E$e7 <- list(
    titulo = "Escala frente a anisotropía: el vecino más próximo de cada sede",
    modulos = c(2L, 6L),
    enunciado = paste(
      sprintf("Con las %s sedes de `taller2_sedes.gpkg`, busca el vecino más próximo de cada una", mil(n7)),
      "con cuatro medidas de distancia: sobre el elipsoide (lon/lat y `sf_use_s2(FALSE)`), que",
      "es la referencia; sobre la esfera (lon/lat con s2 encendido); en EPSG:9377; y la euclídea",
      "sobre las columnas de longitud y latitud. (a) ¿A cuántas sedes les cambia el vecino frente",
      "al elipsoide con cada una? (b) ¿Cuánto mide la distancia media al vecino con cada una (la",
      "de grados, por 111\u202f320 m)? (c) Mide, a la latitud media de las sedes, cuánto mide un tramo",
      "este-oeste entre uno norte-sur con cada medida, dividido entre lo mismo sobre el elipsoide.",
      "¿Qué medidas cambian vecinos, y por qué no las que solo se equivocan de escala?"),
    pista = paste(
      "Para (c) basta un tramo de 0.01° en cada dirección desde el centro de las sedes. Un",
      "cociente de 1 quiere decir que la medida trata igual las dos direcciones. Ojo con las",
      "sedes que comparten punto: su vecino está a distancia cero con cualquier medida."),
    pasos = list(
      list(paso = "Sedes", valor = as.integer(n7)),
      list(paso = "Sedes con otra en el mismo punto (vecino a 0 m)", valor = as.integer(en_cero)),
      list(paso = "(a) Vecinos cambiados frente al elipsoide: esfera, 9377 y grados",
           valor = as.integer(cambian7)),
      list(paso = "(b) Distancia media al vecino: elipsoide, esfera, 9377 y grados (m)",
           valor = r10(dvec)),
      list(paso = "(c) Anisotropía frente al elipsoide: esfera, 9377 y grados", valor = r10(aniso)),
      list(paso = "En las sedes que cambian, el vecino elegido está más lejos que el verdadero, como mucho (%)",
           valor = r10(100 * max(hueco)))
    ),
    solucion = list(
      n = as.integer(n7), n_en_cero = as.integer(en_cero),
      medidas = names(M7),
      cambian = as.list(cambian7),
      d_vecino_media_m = as.list(setNames(r10(dvec), names(dvec))),
      escala = as.list(setNames(r10(dvec[-1] / dvec["elipsoide"]), names(dvec)[-1])),
      anisotropia = as.list(setNames(r10(aniso), names(aniso))),
      hueco_max_pct = r10(100 * max(hueco)),
      lat_media = r10(c7[2])
    ),
    lectura = paste(
      sprintf(paste("EPSG:9377 no cambia ningún vecino aunque mida las distancias un %s %% más",
                    "cortas que el elipsoide: es conforme, y a esta escala un error que encoge igual",
                    "en todas las direcciones no altera ningún orden. Su cociente de (c) es %s."),
              f5(100 * (1 - dvec["epsg9377"] / dvec["elipsoide"])), f5(aniso["epsg9377"])),
      sprintf(paste("La esfera y los grados sí cambian vecinos (%d y %d), y lo que comparten no es",
                    "el error de escala sino la anisotropía: la esfera mide el tramo este-oeste,",
                    "frente al norte-sur, con un cociente de %s, y los grados, de %s. En los vecinos",
                    "cambiados el elegido está como mucho un %s %% más lejos que el verdadero: son",
                    "casi empates, que una medida que trata distinto las dos direcciones desempata",
                    "al revés."),
              cambian7["esfera"], cambian7["grados"], f5(aniso["esfera"]), f5(aniso["grados"]),
              f5(100 * max(hueco))),
      "Es la otra mitad del ejercicio 4: allí el umbral fallaba por la escala, que con el",
      "orden no hace nada; aquí el orden falla, poco, por la anisotropía.")
  )

  # -------------------------------------------------------------------
  # E8 · Elegir familia midiendo (módulo 3)
  # -------------------------------------------------------------------
  message("  E8 · elegir la familia midiendo")
  ll8 <- st_transform(muni, 4326)
  ref8 <- tapply(area_elip(ll8), muni$departamento, sum)
  CRS8 <- list(c("Web Mercator", "EPSG:3857"), c("MAGNA-SIRGAS Origen Nacional", "EPSG:9377"),
               c("Equal Earth", "EPSG:8857"), c("Robinson", "ESRI:54030"),
               c("Azimutal equidistante (Bogotá)",
                 "+proj=aeqd +lat_0=4.711 +lon_0=-74.0721 +ellps=WGS84 +units=m +no_defs"))
  raz8 <- lapply(CRS8, function(cr)
    tapply(as.numeric(st_area(st_transform(ll8, cr[2]))), muni$departamento, sum) / ref8)
  sep8 <- vapply(raz8, function(r) max(r) / min(r), numeric(1))
  med8 <- vapply(raz8, stats::median, numeric(1))
  nom8 <- vapply(CRS8, `[`, "", 1)
  i_ee <- which(nom8 == "Equal Earth")
  i_me <- which(nom8 == "Web Mercator")
  if (which.min(sep8) != i_ee) stop("E8: Equal Earth ya no es la que menos separa a los departamentos")
  if (!(abs(med8[i_ee] - 1) < 1e-3 && abs(med8[which(nom8 == "Robinson")] - 1) > 0.1))
    stop("E8: Equal Earth ya no conserva la escala de las áreas, o Robinson ya no la cambia en más de un 10 %")
  if (!(sep8[which(nom8 == "Robinson")] < sep8[i_me]))
    stop("E8: Robinson ya no separa menos que Web Mercator, y la lectura lo afirma")
  # Verificación de la T5.2 (H4): lo que le queda a Equal Earth no es de la
  # proyección, sino de los bordes simplificados del extracto, que el elipsoide
  # lee como geodésicas y el plano como rectas. Densificados cada 2 km, se va.
  ll8d <- con_s2(FALSE, st_segmentize(ll8, units::set_units(2, km)))
  ref8d <- tapply(area_elip(ll8d), muni$departamento, sum)
  r8d <- tapply(as.numeric(st_area(st_transform(ll8d, CRS8[[i_ee]][2]))), muni$departamento, sum) / ref8d
  sep8d <- max(r8d) / min(r8d)
  if (!(sep8d - 1 < (sep8[i_ee] - 1) / 100))
    stop("E8: densificar los bordes ya no lleva la separación de Equal Earth a casi nada")
  # H5: Mercator separa poco porque Colombia está CERCA del ecuador.
  lat8 <- max(abs(st_bbox(ll8)[c("ymin", "ymax")]))
  if (!(lat8 < 15)) stop("E8: el extracto ya no queda a menos de 15° del ecuador")
  E$e8 <- list(
    titulo = "Elegir la familia de proyección midiendo",
    modulos = c(3L),
    enunciado = paste(
      "Vas a publicar un mapa de densidad por departamento (casos por km²) con el área medida",
      "sobre el propio mapa. Con `cap2_municipios.gpkg`, mide el área de cada departamento",
      "(la suma de sus municipios) sobre el elipsoide y en cinco proyecciones: Web Mercator",
      "(EPSG:3857), MAGNA-SIRGAS Origen Nacional (EPSG:9377), Equal Earth (EPSG:8857), Robinson",
      "(ESRI:54030) y la azimutal equidistante centrada en Bogotá",
      "(`+proj=aeqd +lat_0=4.711 +lon_0=-74.0721`). Para cada una calcula la razón entre el área",
      "proyectada y la geodésica en cada departamento. (a) ¿Cuál es la razón mediana? (b) ¿Cuánto",
      "vale la mayor entre la menor, que es lo que la proyección por sí sola puede inflar la",
      "densidad de un departamento frente a otro? (c) ¿Qué familia elegirías, y por qué no",
      "importa que una proyección encoja todas las áreas por igual?"),
    pista = paste(
      "Una densidad comparada entre departamentos no cambia si todas las áreas se multiplican",
      "por el mismo número: lo que importa es cuánto se separan las razones entre sí, no su",
      "nivel."),
    pasos = list(
      list(paso = "Departamentos", valor = as.integer(length(ref8))),
      list(paso = "(a) Razón mediana: 3857, 9377, Equal Earth, Robinson y azimutal",
           valor = r10(med8)),
      list(paso = "(b) Mayor entre menor: 3857, 9377, Equal Earth, Robinson y azimutal",
           valor = r10(sep8)),
      list(paso = "(b) Web Mercator: el departamento más inflado y el menos",
           valor = sprintf("%s; %s", names(which.max(raz8[[i_me]])), names(which.min(raz8[[i_me]])))),
      list(paso = "(b) Equal Earth: razón mínima y máxima",
           valor = r10(range(raz8[[i_ee]]))),
      list(paso = "(c) La que menos separa a los departamentos",
           valor = sprintf("%s (%s), de igual área", nom8[i_ee], CRS8[[i_ee]][2]))
    ),
    solucion = list(
      n_departamentos = as.integer(length(ref8)),
      proyeccion = nom8, crs = vapply(CRS8, `[`, "", 2),
      razon_mediana = r10(med8), mayor_entre_menor = r10(sep8),
      mercator = list(mas_inflado = names(which.max(raz8[[i_me]])),
                      menos_inflado = names(which.min(raz8[[i_me]]))),
      equal_earth = list(min = r10(min(raz8[[i_ee]])), max = r10(max(raz8[[i_ee]])),
                         dpto_min = names(which.min(raz8[[i_ee]])), dpto_max = names(which.max(raz8[[i_ee]])),
                         # el exceso sobre 1 y no la razón: 1.0000009 a seis decimales es
                         # 1.000001, la cifra que prueba_texto inyecta como defecto de la
                         # razón mínima de 9377 (1.0000001), y el índice la absorbería
                         exceso_densificado = r10(sep8d - 1)),
      lat_max_abs = r10(lat8),
      elegida = nom8[i_ee]
    ),
    lectura = paste(
      sprintf(paste("Equal Earth es la que menos separa a los departamentos: la mayor de sus razones",
                    "entre la menor vale %s, de %s en %s a %s en %s. Es de igual área, y lo que queda es",
                    "pequeño frente a las demás: %s para Web Mercator, %s para 9377, %s para Robinson y %s",
                    "para la azimutal. Y lo que le queda no es de la proyección: los bordes del extracto",
                    "simplificado se leen como geodésicas sobre el elipsoide y como rectas en el plano.",
                    "Densificándolos cada 2 km, la separación de Equal Earth baja a %s."),
              f5(sep8[i_ee]), f5(min(raz8[[i_ee]])), names(which.min(raz8[[i_ee]])),
              f5(max(raz8[[i_ee]])), names(which.max(raz8[[i_ee]])), f5(sep8[i_me]),
              f5(sep8[nom8 == "MAGNA-SIRGAS Origen Nacional"]), f5(sep8[nom8 == "Robinson"]),
              f5(sep8[nom8 == "Azimutal equidistante (Bogotá)"]), f5(sep8d)),
      sprintf(paste("Robinson encoge todas las áreas, con una razón mediana de %s, y aun así separa",
                    "menos a los departamentos que Web Mercator, cuya mediana es %s: para comparar",
                    "densidades lo que cuenta es la separación, no el nivel. Mercator separa poco",
                    "aquí porque Colombia está cerca del ecuador, a %.0f° de él como mucho; el más",
                    "inflado es %s, y el mismo mapa sobre un país lejos del ecuador separaría mucho",
                    "más (módulo 3)."),
              f5(med8[nom8 == "Robinson"]), f5(med8[i_me]), lat8, names(which.max(raz8[[i_me]]))),
      "Ninguna de las conformes ni de las de compromiso conserva el área; para un mapa de",
      "densidad, la familia se elige por la propiedad que el mapa necesita, y aquí es la de",
      "igual área.")
  )

  # -------------------------------------------------------------------
  # E9 · Tres formatos, dos escritores (módulo 7; X2)
  # -------------------------------------------------------------------
  message("  E9 · tres formatos y dos escritores")
  sedes9 <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
  cols9 <- setdiff(names(sedes9), attr(sedes9, "sf_column"))
  txt9 <- cols9[vapply(cols9, function(cl) is.character(sedes9[[cl]]), logical(1))]
  log9 <- cols9[vapply(cols9, function(cl) is.logical(sedes9[[cl]]), logical(1))]
  dir9 <- tempfile("e9_"); dir.create(dir9)
  on.exit(unlink(dir9, recursive = TRUE), add = TRUE)
  aviso9 <- character()
  withCallingHandlers(
    st_write(sedes9, file.path(dir9, "sedes.shp"), quiet = TRUE),
    warning = function(w) { aviso9 <<- c(aviso9, conditionMessage(w)); invokeRestart("muffleWarning") })
  st_write(sedes9, file.path(dir9, "sedes.gpkg"), quiet = TRUE)
  st_write(sedes9, file.path(dir9, "sedes.geojson"), quiet = TRUE)
  # GDAL sin sf, con la codificación UTF-8 declarada: lo que hace geopandas.
  gdal_utils("vectortranslate", "entrega/datos/taller2_sedes.gpkg", file.path(dir9, "gdal.shp"),
             options = c("-lco", "ENCODING=UTF-8"), quiet = TRUE)
  lee9 <- function(f) {
    r <- suppressWarnings(st_read(file.path(dir9, f), quiet = TRUE))
    nm <- setdiff(names(r), attr(r, "sf_column"))
    if (length(nm) != length(cols9)) stop("E9: ", f, " no conserva el número de columnas")
    rotos <- sum(vapply(seq_along(txt9), function(k) {
      a <- r[[nm[match(txt9[k], cols9)]]]; b <- sedes9[[txt9[k]]]
      sum(xor(is.na(a), is.na(b)) | (!is.na(a) & !is.na(b) & a != b))
    }, numeric(1)))
    list(cambiados = as.integer(sum(nm != cols9)),
         tipo_logico = unique(vapply(nm[match(log9, cols9)], function(cl) class(r[[cl]])[1], "")),
         na_estrato = as.integer(sum(is.na(r[[nm[match("estrato", cols9)]]]))),
         valores_rotos = as.integer(rotos))
  }
  nm_sf9 <- setdiff(names(suppressWarnings(st_read(file.path(dir9, "sedes.shp"), quiet = TRUE))), "geometry")
  cortos_sf9 <- as.integer(sum(nm_sf9 != cols9 & nchar(cols9) <= 10))
  R9 <- lapply(c(shp = "sedes.shp", gpkg = "sedes.gpkg", geojson = "sedes.geojson", gdal = "gdal.shp"), lee9)
  peso <- function(base) sum(file.size(list.files(dir9, paste0("^", base, "\\."), full.names = TRUE)))
  bytes9 <- c(shp = peso("sedes") - file.size(file.path(dir9, "sedes.gpkg")) -
                file.size(file.path(dir9, "sedes.geojson")),
              gpkg = file.size(file.path(dir9, "sedes.gpkg")),
              geojson = file.size(file.path(dir9, "sedes.geojson")))
  dbf9 <- file.size(file.path(dir9, "sedes.dbf"))
  partes_shp <- sort(list.files(dir9, "^sedes\\.(shp|shx|dbf|prj|cpg)$"))
  # Los nombres de sede que el shapefile de sf rompe, y el carácter que los rompe.
  fuera_latin1 <- which(is.na(iconv(sedes9$nombre, "UTF-8", "latin1")))
  caracter9 <- unique(unlist(lapply(sedes9$nombre[fuera_latin1], function(s) {
    ch <- strsplit(s, "")[[1]]; ch[is.na(iconv(ch, "UTF-8", "latin1"))]
  })))
  # D6: lo que la lectura afirma de sf y de GDAL.
  if (!(cortos_sf9 > 0L && R9$shp$cambiados > R9$gdal$cambiados && R9$gdal$cambiados > 0L && any(grepl("abbreviated", aviso9))))
    stop("E9: sf ya no abrevia más nombres que GDAL, o ya no avisa")
  if (!(identical(R9$shp$tipo_logico, "integer") && identical(R9$gpkg$tipo_logico, "logical")))
    stop("E9: el lógico ya no vuelve como entero del shapefile y como lógico del GeoPackage")
  if (!(R9$shp$valores_rotos == length(fuera_latin1) && length(fuera_latin1) > 0L &&
        R9$gdal$valores_rotos == 0L && R9$gpkg$valores_rotos == 0L && R9$geojson$valores_rotos == 0L))
    stop("E9: los nombres rotos ya no son exactamente los que no caben en Latin-1, solo en el shapefile de sf")
  if (!(all(vapply(R9, `[[`, 0L, "na_estrato") == sum(is.na(sedes9$estrato)))))
    stop("E9: algún formato pierde o inventa NA en estrato")
  if (!(which.max(bytes9) == 1L)) stop("E9: el shapefile ya no es el más pesado de los tres")
  E$e9 <- list(
    titulo = "Tres formatos y dos escritores",
    modulos = c(7L),
    enunciado = paste(
      sprintf("Escribe las %s sedes de `taller2_sedes.gpkg` en shapefile, GeoPackage y GeoJSON con", mil(nrow(sedes9))),
      "`st_write`, y léelas de vuelta. Para cada formato: (a) ¿cuántos nombres de columna",
      sprintf("cambian, de %d? (b) ¿Con qué tipo vuelven las columnas lógicas? (c) ¿Cuántos `NA` de", length(cols9)),
      "`estrato` sobreviven, y cuántos valores de texto vuelven distintos? (d) ¿Cuánto pesa cada",
      "archivo (el shapefile, sumando sus partes)? (e) Escribe el shapefile otra vez sin sf,",
      "con GDAL y la codificación UTF-8 declarada, que es lo que hace geopandas: ¿qué cambia?"),
    pista = paste(
      "Para (e), en R: `gdal_utils(\"vectortranslate\", origen, destino, options = c(\"-lco\",",
      "\"ENCODING=UTF-8\"))`. Para encontrar el carácter que no viaja, `iconv(x, \"UTF-8\",",
      "\"latin1\")` devuelve `NA` en lo que no cabe en Latin-1."),
    pasos = list(
      list(paso = "Sedes y columnas", valor = as.integer(c(nrow(sedes9), length(cols9)))),
      list(paso = "(a) Nombres cambiados: shapefile de sf, GeoPackage y GeoJSON",
           valor = as.integer(c(R9$shp$cambiados, R9$gpkg$cambiados, R9$geojson$cambiados))),
      list(paso = "(b) Tipo de las lógicas al volver: shapefile, GeoPackage y GeoJSON",
           valor = sprintf("%s, %s y %s", R9$shp$tipo_logico, R9$gpkg$tipo_logico, R9$geojson$tipo_logico)),
      list(paso = "(c) NA de estrato que sobreviven, en los tres",
           valor = as.integer(c(R9$shp$na_estrato, R9$gpkg$na_estrato, R9$geojson$na_estrato))),
      list(paso = "(c) Valores de texto que vuelven distintos: shapefile, GeoPackage y GeoJSON",
           valor = as.integer(c(R9$shp$valores_rotos, R9$gpkg$valores_rotos, R9$geojson$valores_rotos))),
      list(paso = "(d) Bytes: shapefile (sus partes), GeoPackage y GeoJSON", valor = as.integer(bytes9)),
      list(paso = "(e) GDAL con UTF-8: nombres cambiados y valores de texto distintos",
           valor = as.integer(c(R9$gdal$cambiados, R9$gdal$valores_rotos)))
    ),
    solucion = list(
      n = as.integer(nrow(sedes9)), n_columnas = as.integer(length(cols9)),
      columnas_logicas = log9, columnas_texto = txt9,
      formatos = R9, bytes = as.list(bytes9), partes_shp = partes_shp,
      aviso_sf = unique(aviso9),
      rotos_caracter = caracter9, rotos_sedes = sedes9$nombre[fuera_latin1],
      na_estrato = as.integer(sum(is.na(sedes9$estrato))),
      cortos_cambiados_sf = cortos_sf9, bytes_dbf = as.integer(dbf9),
      shp_el_mas_pesado = TRUE
    ),
    lectura = paste(
      sprintf(paste("El shapefile de sf cambia %d de los %d nombres de columna, %d de ellos de diez",
                    "caracteres o menos, que cabían: abrevia quitando letras, y avisa. GDAL solo corta",
                    "los que pasan de diez y cambia %d. Las lógicas vuelven del",
                    "shapefile como enteras, y del GeoPackage y del GeoJSON, como lógicas. Los %d `NA` de",
                    "`estrato` sobreviven en los tres formatos."),
              R9$shp$cambiados, length(cols9), cortos_sf9, R9$gdal$cambiados, sum(is.na(sedes9$estrato))),
      sprintf(paste("La codificación es la trampa nueva. Las tildes viajan en el shapefile de sf, pero",
                    "%d nombres de sede vuelven cambiados: llevan «%s», que no existe en Latin-1. Con GDAL",
                    "y UTF-8 declarada no se rompe ninguno."),
              length(fuera_latin1), paste(caracter9, collapse = "», «")),
      sprintf(paste("Y aquí el shapefile es el archivo más pesado: %s bytes entre sus partes, frente a",
                    "%s del GeoPackage y %s del GeoJSON. Con puntos la geometría pesa poco y manda la",
                    "tabla: el .dbf son %s de esos bytes. Con los polígonos del módulo 7 era al revés:",
                    "cuál formato pesa menos depende del dato."),
              mil(bytes9["shp"]), mil(bytes9["gpkg"]), mil(bytes9["geojson"]), mil(dbf9)))
  )

  # -------------------------------------------------------------------
  # E10 · La DE-9IM de las localidades (módulo 10; X1)
  # -------------------------------------------------------------------
  message("  E10 · la DE-9IM de las localidades")
  loc10 <- st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE)
  m10 <- nrow(loc10)
  R10 <- st_relate(loc10, loc10)
  arriba10 <- upper.tri(R10)
  # H13: el orden, explícito y el mismo que el del Python (cuenta decreciente, y a
  # igual cuenta la cadena en orden alfabético).
  t10 <- table(R10[arriba10])
  tabla10 <- t10[order(-as.integer(t10), names(t10))]
  # H15: la matriz de un solo par, la de una localidad rodeada por otra.
  rodea10 <- which(R10 == "FF2F1F212" & arriba10, arr.ind = TRUE)
  cuenta_patron <- function(p) as.integer(sum(st_relate(loc10, loc10, pattern = p, sparse = FALSE)[arriba10]))
  tocan_linea <- cuenta_patron("F***1****")
  toca <- as.integer(sum(st_touches(loc10, loc10, sparse = FALSE)[arriba10]))
  corta <- as.integer(sum(st_intersects(loc10, loc10, sparse = FALSE)[arriba10]))
  solap <- which(st_overlaps(loc10, loc10, sparse = FALSE) & arriba10, arr.ind = TRUE)
  solap <- solap[order(solap[, 1], solap[, 2]), , drop = FALSE]
  area_solap <- vapply(seq_len(nrow(solap)), function(k)
    as.numeric(st_area(st_intersection(st_geometry(loc10)[solap[k, 1]], st_geometry(loc10)[solap[k, 2]]))),
    numeric(1))
  par_txt <- function(ij) sprintf("%s–%s", loc10$localidad[ij[1]], loc10$localidad[ij[2]])
  solap_txt <- paste(vapply(seq_len(nrow(solap)), function(k) par_txt(solap[k, ]), ""), collapse = "; ")
  esquinas <- which(R10 == "FF2F01212" & arriba10, arr.ind = TRUE)
  union10 <- st_union(loc10)
  huecos <- unlist(lapply(st_geometry(st_cast(union10, "POLYGON")), function(p)
    if (length(p) > 1) vapply(p[-1], function(r) as.numeric(st_area(st_sfc(st_polygon(list(r)), crs = st_crs(loc10)))),
                              numeric(1)) else NULL))
  if (!all(st_is_valid(loc10))) stop("E10: hay localidades inválidas")
  if (nrow(rodea10) != 1L || as.integer(tabla10[["FF2F1F212"]]) != 1L)
    stop("E10: la matriz FF2F1F212 ya no es la de un solo par")
  if (!(nrow(solap) > 0 && max(area_solap) < 1 && toca + nrow(solap) == corta &&
        tocan_linea + nrow(esquinas) == toca))
    stop("E10: los solapes ya no son astillas de menos de 1 m², o las cuentas de los predicados ya no cuadran")
  E$e10 <- list(
    titulo = "Quién es vecina de quién: la DE-9IM de las localidades",
    modulos = c(10L),
    enunciado = paste(
      sprintf("Con las %d localidades de `taller2_localidades.gpkg`, calcula la matriz DE-9IM de cada", m10),
      "par con `st_relate`. (a) ¿Cuántos pares hay, y cuántas matrices distintas salen, con",
      "cuántos pares cada una? (b) ¿Cuántos pares son vecinos por el patrón `F***1****` (comparten",
      "un tramo de borde) y cuántos para `st_touches`? (c) ¿Cuántos pares se SOLAPAN, cuáles, y",
      "cuánta superficie comparten? (d) ¿Cuántos pares devuelve `st_intersects`, y qué definición",
      "de vecindad usarías para una matriz de pesos?"),
    pista = paste(
      "`st_relate(x, x)` devuelve una matriz de cadenas: quédate con el triángulo superior.",
      "Un par que se solapa tiene un 2 en la primera casilla (interior con interior): ni",
      "`st_touches` ni `F***1****` lo cuentan, aunque las dos localidades sean vecinas."),
    pasos = list(
      list(paso = "Localidades, todas válidas", valor = as.integer(m10)),
      list(paso = "(a) Pares", valor = as.integer(sum(arriba10))),
      list(paso = "(a) Matrices distintas, con sus pares",
           valor = paste(sprintf("%s (%d)", names(tabla10), as.integer(tabla10)), collapse = "; ")),
      list(paso = "(b) Vecinos por F***1**** y por st_touches", valor = c(tocan_linea, toca)),
      list(paso = "(c) Pares que se solapan", valor = as.integer(nrow(solap))),
      list(paso = "(c) Cuáles", valor = solap_txt),
      list(paso = "(c) Superficie que comparten (mm²)", valor = r10(1e6 * area_solap)),
      list(paso = "(d) Pares para st_intersects", valor = corta),
      list(paso = "Huecos de la unión", valor = as.integer(length(huecos))),
      list(paso = "Área de los huecos (mm²)", valor = r10(1e6 * huecos))
    ),
    solucion = list(
      n = as.integer(m10), n_pares = as.integer(sum(arriba10)),
      matrices = as.list(setNames(as.integer(tabla10), names(tabla10))),
      tocan_linea = tocan_linea, touches = toca, intersects = corta,
      solapan = list(n = as.integer(nrow(solap)),
                     pares = lapply(seq_len(nrow(solap)), function(k) loc10$localidad[solap[k, ]]),
                     area_mm2 = r10(1e6 * area_solap)),
      esquinas = lapply(seq_len(nrow(esquinas)), function(k) loc10$localidad[esquinas[k, ]]),
      huecos_mm2 = r10(1e6 * huecos)
    ),
    lectura = paste(
      sprintf(paste("De %d pares, %d no se tocan (%s) y el resto se reparte en pocas matrices. %d",
                    "comparten un tramo de borde, %d se tocan solo en un punto, y %s se solapan:",
                    "%s, con %s mm² en común: astillas, dos polígonos que debían encajar y se pisan.",
                    "La unión de las localidades deja además %d huecos."),
              sum(arriba10), as.integer(tabla10[names(tabla10) == "FF2FF1212"]), "FF2FF1212",
              tocan_linea, nrow(esquinas), nrow(solap), solap_txt,
              paste(f5(1e6 * area_solap), collapse = " y "), length(huecos)),
      sprintf(paste("La consecuencia está en la vecindad. `st_touches` da %d pares y `F***1****`, %d:",
                    "los dos dejan fuera los %d que se solapan, porque exigen que los interiores no se",
                    "corten, y esas localidades son vecinas. `st_intersects` da %d, que son los de",
                    "`st_touches` más los solapados. Para una matriz de pesos lo seguro es preguntar",
                    "si dos polígonos se cortan y no si se tocan, o arreglar antes las astillas;",
                    "el capítulo 6 construye esas matrices."),
              toca, tocan_linea, nrow(solap), corta),
      sprintf(paste("La matriz %s, la de un solo par, es la de %s y %s. Su sexta casilla es F:",
                    "el borde de %s no toca el exterior de %s, así que todo su contorno está sobre el",
                    "de la otra, que la rodea."),
              "FF2F1F212", loc10$localidad[rodea10[1, 1]], loc10$localidad[rodea10[1, 2]],
              loc10$localidad[rodea10[1, 1]], loc10$localidad[rodea10[1, 2]]))
  )

  # -------------------------------------------------------------------
  # E11 · Cuánto ahorra el índice espacial (módulo 11)
  # -------------------------------------------------------------------
  message("  E11 · cuánto ahorra el índice espacial")
  capa <- list(sedes = st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE),
               localidades = st_read("entrega/datos/taller2_localidades.gpkg", quiet = TRUE),
               estaciones = st_read("entrega/datos/taller1_estaciones.gpkg", quiet = TRUE),
               departamentos = st_read("entrega/datos/taller1_departamentos.gpkg", quiet = TRUE),
               municipios = muni)
  if (!all(vapply(capa, function(x) isTRUE(st_crs(x)$epsg == 9377L), logical(1))))
    stop("E11: alguna capa ya no viene en EPSG:9377")
  une <- function(pt, pol) {
    p <- capa[[pt]]; q <- capa[[pol]]
    xy11 <- st_coordinates(p)
    cj <- t(vapply(st_geometry(q), function(g) as.numeric(st_bbox(g)), numeric(4)))
    cand <- sum(vapply(seq_len(nrow(xy11)), function(i)
      sum(xy11[i, 1] >= cj[, 1] & xy11[i, 1] <= cj[, 3] & xy11[i, 2] >= cj[, 2] & xy11[i, 2] <= cj[, 4]),
      integer(1)))
    exactos <- sum(lengths(st_intersects(p, q)))
    list(puntos = pt, poligonos = pol, n = nrow(p), m = nrow(q),
         posibles = as.numeric(nrow(p)) * nrow(q), candidatos = as.integer(cand),
         pertenencias = as.integer(exactos),
         reduccion = r10(as.numeric(nrow(p)) * nrow(q) / cand), por_punto = r10(cand / nrow(p)))
  }
  J11 <- list(une("sedes", "localidades"), une("estaciones", "departamentos"),
              une("estaciones", "municipios"), une("sedes", "municipios"))
  red11 <- vapply(J11, `[[`, 0, "reduccion"); pp11 <- vapply(J11, `[[`, 0, "por_punto")
  m11 <- vapply(J11, `[[`, 0, "m")
  # La primera unión es la del módulo 11, que sale de genera_cap2.R: tienen que coincidir.
  ig11 <- jsonlite::fromJSON(file.path(SALIDAS, "cap2_datos.json"))$ingenieria$join
  if (!(J11[[1]]$posibles == ig11$pares_fuerza_bruta && J11[[1]]$candidatos == ig11$pares_tras_cajas &&
        J11[[1]]$pertenencias == ig11$aciertos_exactos))
    stop("E11: la unión de sedes y localidades ya no da los pares del módulo 11")
  if (!(all(diff(red11[order(m11)]) > 0) && max(pp11) < 3))
    stop("E11: la reducción ya no crece con el número de polígonos, o algún punto pasa de 3 candidatos")
  etq11 <- vapply(J11, function(j) sprintf("%s × %s", j$puntos, j$poligonos), "")
  fila11 <- function(k) list(paso = sprintf("(a) %s: pares posibles, candidatos tras las cajas y pertenencias",
                                            etq11[k]),
                             valor = c(J11[[k]]$posibles, J11[[k]]$candidatos, J11[[k]]$pertenencias))
  E$e11 <- list(
    titulo = "Cuánto ahorra el índice espacial",
    modulos = c(11L),
    enunciado = paste(
      "El módulo 11 midió cuánto filtra la caja envolvente al unir las sedes con las",
      "localidades. Repite la cuenta con cuatro uniones de puntos en polígonos: sedes ×",
      "localidades, estaciones × departamentos, estaciones × municipios (`cap2_municipios.gpkg`)",
      "y sedes × municipios. (a) Para cada una: pares posibles (puntos por polígonos), pares",
      "candidatos (el punto cae en la caja del polígono) y pertenencias reales",
      "(`st_intersects`). (b) ¿Cuánto reduce el filtro de cajas el trabajo, en cada una, y",
      "cuántos candidatos le quedan a cada punto? (c) ¿De qué depende el ahorro?"),
    pista = paste(
      "La caja de cada polígono sale de `st_bbox`; un punto es candidato de un polígono si cae",
      "dentro de su caja, borde incluido. En Python, el árbol `shapely.STRtree(polígonos)` y su",
      "método `.query(puntos)` devuelven exactamente esos pares."),
    pasos = c(lapply(seq_along(J11), fila11), list(
      list(paso = "(b) Reducción (posibles entre candidatos), en las cuatro", valor = r10(red11)),
      list(paso = "(b) Candidatos por punto, en las cuatro", valor = r10(pp11)),
      list(paso = "(c) Polígonos de cada unión", valor = as.integer(m11)))),
    solucion = list(uniones = J11, reduccion_crece_con_m = TRUE),
    lectura = paste(
      sprintf(paste("El filtro de cajas deja a cada punto con %s a %s candidatos, haya %s polígonos o %s:",
                    "un punto cae en la caja de su polígono y en la de unos pocos vecinos, y en ninguna",
                    "más. Por eso la reducción crece con el número de polígonos: de %s con las %d",
                    "localidades a %s con los %s municipios. Con pocos polígonos grandes el índice ahorra",
                    "poco; con muchos pequeños, casi todo."),
              f5(min(pp11)), f5(max(pp11)), mil(min(m11)), mil(max(m11)),
              f5(red11[1]), J11[[1]]$m, f5(red11[4]), mil(J11[[4]]$m)),
      "La comprobación exacta, la de `st_intersects`, solo hace falta sobre los candidatos:",
      "es la idea del índice espacial del módulo 11.")
  )

  E$meta <- list(capitulo = 2L, semilla = SEMILLA, n_ejercicios = 11L,
                 generado = format(Sys.Date()), r = R.version.string)

  write_json(E, file.path(SALIDAS, "cap2_soluciones.json"),
             auto_unbox = TRUE, digits = 10, pretty = TRUE, na = "null")
  kb <- file.size(file.path(SALIDAS, "cap2_soluciones.json")) / 1024
  message(sprintf("\ncap2_soluciones.json  %.1f KB", kb))
  message(sprintf("  E1 · por departamento: 9377 gana en %d; su zona gana a 9377 en %d",
                  E$e1$solucion$gana_9377, E$e1$solucion$gana_zona))
  message(sprintf("  E2 · el buffer en grados cambia la cuenta de %d sedes a 500 m (%.4f %%) y %d a 1 km",
                  E$e2$solucion$radios[[2]]$n_cambian, E$e2$solucion$radios[[2]]$pct_cambian,
                  E$e2$solucion$radios[[3]]$n_cambian))
  message(sprintf("  E3 · caja real %s · departamento real %s · desplazados %s y %s",
                  paste(E$e3$solucion$real$caja, collapse = "/"), paste(E$e3$solucion$real$departamento, collapse = "/"),
                  paste(E$e3$solucion$desplazado$caja, collapse = "/"),
                  paste(E$e3$solucion$desplazado$departamento, collapse = "/")))
  message(sprintf("  E4 · vecino más próximo: %d cambian · umbral de 200 km: %d pares discrepan (%.4f %% de los vecinos)",
                  E$e4$solucion$n_cambia_vecino, E$e4$solucion$umbrales[[4]]$discrepan,
                  E$e4$solucion$umbrales[[4]]$pct_sobre_los_vecinos))
  message(sprintf("  E5 · sigma máximo para el 1 %%: %.4f m (%d decimales de coordenada)",
                  E$e5$solucion$sigma_max_m, E$e5$solucion$redondeo$decimales_que_cumplen))
  message(sprintf("  E6 · datum: %.2f m de media, %d estaciones cambian de departamento",
                  E$e6$solucion$d4218_m$media, E$e6$solucion$cambian$n))
  message(sprintf("  E7 · vecinos cambiados: esfera %d, 9377 %d, grados %d",
                  E$e7$solucion$cambian$esfera, E$e7$solucion$cambian$epsg9377, E$e7$solucion$cambian$grados))
  message(sprintf("  E8 · mayor/menor de Equal Earth %.6f", E$e8$solucion$mayor_entre_menor[3]))
  message(sprintf("  E9 · sf cambia %d nombres, GDAL %d", E$e9$solucion$formatos$shp$cambiados,
                  E$e9$solucion$formatos$gdal$cambiados))
  message(sprintf("  E10 · touches %d, F***1**** %d, solapan %d", E$e10$solucion$touches,
                  E$e10$solucion$tocan_linea, E$e10$solucion$solapan$n))
  message(sprintf("  E11 · reducciones %s", paste(sprintf("%.3f", vapply(E$e11$solucion$uniones, `[[`, 0, "reduccion")), collapse = ", ")))
  invisible(E)
}

# =====================================================================
# CAPÍTULO 3 — «Cartografía estadística y el MAUP»
#
# Los cuatro ejercicios recorren la columna vertebral del capítulo: elegir
# el mapa (E1), normalizar (E2), trazar las zonas (E3) y decidir qué se
# publica cuando el dato admite dos lecturas (E4). Ninguno repite un
# módulo: cada uno lleva su idea un paso más allá y termina en una
# DECISIÓN, que es lo que el capítulo entrena.
# =====================================================================
solucion_cap3 <- function() {
  message("Capítulo 3 · los diez ejercicios guiados")
  suppressPackageStartupMessages({
    library(classInt); library(data.table); library(sf); library(spdep); library(colorspace); library(RColorBrewer)
  })
  set.seed(SEMILLA)
  E <- list()

  # R5 · T5.2: todo lo que un ejercicio lee está en `entrega/datos/`, que es lo que tiene quien lo hace
  # desde el sitio. Ningún ejercicio se contesta copiando la prosa: cambia la variable, el nivel, el dato
  # o la decisión. Cada afirmación de una lectura que dependa del dato o de un paquete lleva su stop().
  d1 <- sf::st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE)
  g2 <- sf::st_read("entrega/datos/cap2_municipios.gpkg", quiet = TRUE)
  mun <- data.frame(divipola = d1$divipola, desercion = d1$desercion, punt = d1$s11_punt_medio)
  mun$municipio <- g2$municipio[match(mun$divipola, g2$divipola)]
  mun$departamento <- g2$departamento[match(mun$divipola, g2$divipola)]
  area <- as.numeric(sf::st_area(g2))[match(mun$divipola, g2$divipola)]
  lee <- function(f) data.table::fread(file.path("entrega/datos", f), encoding = "UTF-8", showProgress = FALSE,
                                       colClasses = list(character = c("divipola")))
  fila <- function(paso, valor) list(paso = paso, valor = valor)
  si <- function(cond, que) if (!isTRUE(cond)) stop(que, call. = FALSE)
  f3 <- function(x) sprintf("%.3f", x)
  f2 <- function(x) sprintf("%.2f", x)
  f1 <- function(x) sprintf("%.1f", x)
  mil <- function(x) format(round(x), big.mark = "\u202f", trim = TRUE, scientific = FALSE)
  # El año del puntaje y el del dot density del módulo 7 salen del JSON del capítulo, no se teclean.
  D3 <- jsonlite::fromJSON(file.path(SALIDAS, "cap3_datos.json"), simplifyVector = FALSE)
  anio_s11 <- D3$fuente$anio

  # ===================================================================
  # E1 · módulo 2 · el umbral del pie del mapa
  # ===================================================================
  message("  E1 · el umbral")
  s <- lee("cap3_municipios_conteo_puntaje.csv")
  UM <- c(30L, 100L, 300L)
  top20 <- function(x) x[order(-punt, divipola)][1:20]$divipola
  low20 <- function(x) x[order(punt, divipola)][1:20]$divipola
  t0 <- top20(s); l0 <- low20(s)
  um <- lapply(UM, function(u) {
    q <- s[n >= u]
    list(umbral = u, fuera = as.integer(nrow(s) - nrow(q)), pct_estudiantes = r10(100 * (1 - sum(q$n) / sum(s$n))),
         sigue_alto = as.integer(length(intersect(t0, top20(q)))), sigue_bajo = as.integer(length(intersect(l0, low20(q)))))
  })
  v <- function(k) vapply(um, function(z) z[[k]], numeric(1))
  peor <- s[order(punt, divipola)][1]
  si(all(diff(v("fuera")) > 0) && all(diff(v("sigue_alto")) <= 0) && all(diff(v("sigue_bajo")) <= 0),
     "E1: la lectura dice que al subir el umbral se quita más y las listas se conservan cada vez menos")
  si(um[[1]]$pct_estudiantes < 0.1 && um[[1]]$sigue_alto >= 19 && um[[1]]$sigue_bajo >= 19 &&
       um[[3]]$sigue_bajo <= 15 && um[[3]]$fuera > 0.3 * nrow(s),
     "E1: la lectura dice que con 30 casi nada cambia y con 300 cambia mucho")
  si(peor$n >= 30, "E1: la lectura dice que el municipio de puntaje más bajo sobrevive al umbral de 30")
  # A6 / 🟡9: lo que el umbral de 30 no resuelve, con la banda del embudo del módulo 2.
  banda <- D3$m2$embudo$banda[[1]]
  margen <- 2 * banda$sd_dentro / sqrt(peor$n)
  si(peor$n >= min(unlist(banda$n)) && peor$n <= max(unlist(banda$n)) && margen > 8,
     "E1: el municipio de menor puntaje está en el quinto más pequeño del embudo y su margen no es despreciable")
  E$e1 <- list(
    titulo = "El umbral del pie del mapa",
    modulos = 2,
    enunciado = paste(
      "Un periódico va a publicar el coropleto del puntaje global medio de Saber 11 por municipio",
      "(`cap3_municipios_conteo_puntaje.csv`: `n` es el número de estudiantes con puntaje de cada",
      "municipio, y `punt`, el promedio de sus puntajes). Quiere un umbral declarado: el municipio con",
      "menos de ese `n` se queda sin color. Compara los umbrales 30, 100 y 300 (se conserva el municipio",
      "con `n` igual o mayor que el umbral).",
      "(a) Para cada umbral, ¿cuántos municipios quedan sin color y qué porcentaje de los estudiantes",
      "representan?",
      "(b) Toma los 20 municipios de puntaje más alto y los 20 de más bajo sin umbral. Con cada umbral,",
      "vuelve a armar las dos listas con los que quedan: ¿cuántos de los originales siguen? (Los empates",
      "de puntaje se resuelven por código, de menor a mayor.)",
      "(c) ¿Qué umbral declararías y qué escribirías al lado del mapa?"),
    pista = paste("Ordena por `punt` y por `divipola` a la vez y quédate con las 20 primeras filas.",
                  "Antes de decidir, mira cuántos estudiantes tiene el municipio de puntaje más bajo de todos."),
    pasos = list(
      fila("(a) Municipios sin color con umbral 30, 100 y 300", v("fuera")),
      fila("(a) Estudiantes que representan, en % (30, 100, 300)", v("pct_estudiantes")),
      fila("(b) De los 20 más altos, los que siguen (30, 100, 300)", v("sigue_alto")),
      fila("(b) De los 20 más bajos, los que siguen (30, 100, 300)", v("sigue_bajo")),
      fila("(c) Estudiantes del municipio de puntaje más bajo", as.integer(peor$n))),
    solucion = list(umbrales = um, n_municipios = as.integer(nrow(s)), n_peor = as.integer(peor$n),
                    sd_dentro = r10(banda$sd_dentro), margen_peor = r10(margen)),
    lectura = paste(
      "No hay un umbral correcto: hay uno declarado y sus consecuencias. Con 30 se esconde muy poco",
      sprintf("(%d municipios, %s %% de los estudiantes) y las dos listas quedan casi igual: eso es lo que gana.", um[[1]]$fuera, f2(um[[1]]$pct_estudiantes)),
      sprintf("Con 300 quedan sin color %d municipios y de los 20 más bajos solo siguen %d: el mapa ya", um[[3]]$fuera, um[[3]]$sigue_bajo),
      "cuenta otra historia, y el lector no lo sabe si el pie no lo dice.",
      "Lo que el 30 no resuelve es el error de muestreo: con la desviación dentro del municipio que usa la",
      sprintf("banda del embudo del módulo 2 para el quinto más pequeño (%.0f puntos), la media del municipio de", banda$sd_dentro),
      sprintf("menor puntaje, con sus %d estudiantes, tiene un margen de unos %.0f puntos arriba o abajo (dos errores estándar), y aun así", peor$n, margen),
      "pasa el umbral. Una elección defendible es 30, escrita al lado del mapa junto con cuántos municipios",
      "quedan sin color, que no son los mismos que no tienen estudiantes, y que un color no es una medida",
      "exacta. Si el periódico quiere el 300, el pie tiene que decir además que la",
      sprintf("lista de los peores cambia en %d de 20 nombres.", 20 - um[[3]]$sigue_bajo)))

  # ===================================================================
  # E2 · módulo 3 · la tasa no siempre deshace los empates
  # ===================================================================
  message("  E2 · tasa y empates")
  nc <- sf::st_drop_geometry(sf::st_read("entrega/datos/cap1_nc.gpkg", quiet = TRUE))
  si(nrow(nc) == 100, "E2: se esperaban 100 condados")
  dos <- function(x, k) {
    a <- classInt::classIntervals(x, n = k, style = "quantile")
    b <- classInt::classIntervals(x, n = k, style = "quantile", intervalClosure = "right")
    ct <- a$brks[2:k]
    si(all.equal(as.numeric(a$brks), as.numeric(quantile(x, seq(0, 1, 1 / k), type = 7))),
       "E2: classInt ya no corta con los cuantiles de tipo 7")
    list(cambian = as.integer(sum(classInt::findCols(a) != classInt::findCols(b))),
         empatan = as.integer(sum(x %in% ct)))
  }
  c79 <- dos(nc$SID79, 5); t79 <- dos(1000 * nc$SID79 / nc$BIR79, 5)
  ks <- 3:8
  barre <- function(anio) vapply(ks, function(k) dos(1000 * nc[[paste0("SID", anio)]] / nc[[paste0("BIR", anio)]], k)$cambian, integer(1))
  b74 <- barre("74"); b79 <- barre("79")
  k74 <- ks[b74 > 0]; k79 <- ks[b79 > 0]
  cortes_dato <- ks[vapply(ks, function(k) any(((100 - 1) * seq_len(k - 1)) %% k == 0), TRUE)]
  si(identical(as.integer(k74), as.integer(k79)) && identical(as.integer(k74), as.integer(cortes_dato)),
     "E2: la lectura dice que los k que fallan son aquellos en que el corte cae en un dato")
  si(c79$cambian > 0 && t79$cambian == 0 && t79$empatan == 0 && c79$empatan == c79$cambian,
     "E2: la lectura dice que el conteo de 1979 cambia y su tasa no, con k = 5")
  ceros <- as.integer(c(sum(nc$SID74 == 0), sum(nc$SID79 == 0)))
  en_cero <- vapply(c("74", "79"), function(a) any(vapply(ks, function(k) any(quantile(1000 * nc[[paste0("SID", a)]] / nc[[paste0("BIR", a)]],
                                                                         seq_len(k - 1) / k) == 0), TRUE)), TRUE)
  si(max(b74) == 2 && max(b79) == 2 && !any(en_cero), "E2: la lectura dice que con tasas cambian pocos y que ningún corte vale cero")
  E$e2 <- list(
    titulo = "La tasa no basta para que dos programas coincidan",
    modulos = 3,
    enunciado = paste(
      "El módulo 3 muestra que con las muertes súbitas de 1974 R y Python discrepan al clasificar por",
      "cuantiles, y que con la tasa no. Comprueba hasta dónde llega eso con `cap1_nc.gpkg`, los 100 condados",
      "de Carolina del Norte: `SID79` son las muertes de 1979 y `BIR79` los nacimientos; la tasa es",
      sprintf("%s · SID / BIR.", mil(1000)), "Cuenta los condados que cambian de clase entre cerrar el intervalo por la izquierda",
      "(lo que hace `classInt`) y por la derecha (lo que hace `mapclassify`), siempre con cuantiles.",
      "(a) Con el conteo `SID79` y k = 5.",
      "(b) Con la tasa de 1979 y k = 5.",
      "(c) Repite la tasa, de 1979 y de 1974 (`SID74`, `BIR74`), con k de 3 a 8: ¿para qué k difieren?",
      "(d) ¿Qué pondrías en la leyenda de un mapa de tasas por cuantiles?"),
    pista = paste("En R, `intervalClosure = \"right\"` cambia el lado cerrado. Con 100 valores, observa",
                  "para qué k la posición del cuantil, (100 − 1) · j / k, es un número entero: ahí el corte es un dato."),
    pasos = list(
      fila("(a) Condados que cambian con el conteo de 1979, k = 5", c79$cambian),
      fila("(a) Condados que valen exactamente un corte", c79$empatan),
      fila("(b) Condados que cambian con la tasa de 1979, k = 5", t79$cambian),
      fila("(c) Los k con diferencias en la tasa (1974 y 1979 coinciden)", as.integer(k74)),
      fila("(c) Condados que cambian con la tasa de 1974, k de 3 a 8", b74),
      fila("(c) Condados que cambian con la tasa de 1979, k de 3 a 8", b79),
      fila("(d) La leyenda declara", "el esquema, el k y el programa (o el lado cerrado)")),
    solucion = list(n = 100L, conteo_1979 = c79, tasa_1979 = t79, ks = ks, cambian_74 = b74, cambian_79 = b79,
                    ks_con_diferencias = as.integer(k74), ceros = ceros),
    lectura = paste(
      sprintf("Las diferencias de la tasa en k = %s no salen de los ceros repetidos, que no tocan ningún corte:", paste(as.integer(k74), collapse = " y ")),
      "salen de que ahí el cuantil es un valor observado. Con 100 condados y k de 3 a 8, (n − 1) · j / k es un",
      sprintf("entero solo para k = %s; el cuantil de tipo 7 es entonces un dato, y el condado que lo tiene cae a un", paste(as.integer(k74), collapse = " y ")),
      sprintf("lado u otro según el programa: %d condados cada vez. Con el conteo son %d, los mismos que valen", max(b74), c79$cambian),
      "exactamente un corte. La leyenda tiene que decir el esquema, el k y el programa (o el lado cerrado),",
      "también con una tasa: que R y Python coincidan con k = 5 no autoriza a suponer que coinciden con k = 6."))

  # ===================================================================
  # E3 · módulos 1, 3 y 4 · el mapa que quieras (el E1 de R1)
  # ===================================================================
  message("  E3 · el mapa que quieras")
  des <- mun$desercion
  ok  <- is.finite(des)
  ESQ <- c("equal", "quantile", "fisher", "sd")
  KS <- 3:9
  rel <- matrix(NA_real_, nrow = sum(ok), ncol = 0)
  cfg <- character(0); n_probadas <- 0L
  tam_baja <- tam_alta <- integer(0)
  for (e in ESQ) for (k in KS) {
    cl <- classInt::classIntervals(des[ok], n = k, style = e)
    cc <- classInt::findCols(cl)
    n_probadas <- n_probadas + 1L
    if (length(cl$brks) - 1L != k) next
    rel <- cbind(rel, (cc - 1) / (k - 1))
    cfg <- c(cfg, sprintf("%s/k=%d", e, k))
    tam_baja <- c(tam_baja, sum(cc == 1)); tam_alta <- c(tam_alta, sum(cc == k))
  }
  si(all(paste0(rep(c("equal", "quantile", "fisher"), each = length(KS)), "/k=", KS) %in% cfg),
     "E3: intervalos iguales, cuantiles y Fisher-Jenks tenían que entregar siempre k clases")
  colnames(rel) <- cfg
  extremo_alto <- apply(rel, 1, max)
  extremo_bajo <- apply(rel, 1, min)
  camaleon <- extremo_alto == 1 & extremo_bajo == 0
  recorrido <- extremo_alto - extremo_bajo
  CUARTO <- 0.25 * sum(ok)
  cam_cuarto <- rowSums(rel[, tam_alta <= CUARTO, drop = FALSE] == 1) > 0 &
    rowSums(rel[, tam_baja <= CUARTO, drop = FALSE] == 0) > 0
  alta4 <- rowSums(rel[, tam_alta <= CUARTO, drop = FALSE] == 1) > 0
  baja4 <- rowSums(rel[, tam_baja <= CUARTO, drop = FALSE] == 0) > 0
  # Lo mismo cerrando por la derecha, que es lo que hace mapclassify (Fisher-Jenks sale igual en los dos). Las clases
  # extremas cambian de tamaño, y con ellas las que caben en un cuarto: quien resuelva en Python obtiene estas cuentas.
  alta4_d <- baja4_d <- logical(sum(ok))
  for (e in ESQ[1:3]) for (k in KS) {
    cl <- classInt::classIntervals(des[ok], n = k, style = e, intervalClosure = if (e == "fisher") "left" else "right")
    cc <- classInt::findCols(cl)
    if (sum(cc == k) <= CUARTO) alta4_d <- alta4_d | cc == k
    if (sum(cc == 1) <= CUARTO) baja4_d <- baja4_d | cc == 1
  }
  si(sum(alta4_d) != sum(alta4) && sum(baja4_d) != sum(baja4) && sum(alta4_d & baja4_d) == 0,
     "E3: la lectura dice que con mapclassify cambian las dos primeras cuentas de (d) y que tampoco queda ninguno en las dos")
  mun_ok <- mun[ok, ]
  si(any(camaleon), "E3: ya no hay ningún municipio con las dos lecturas extremas")
  i_peor <- which(camaleon)[which.max(des[ok][camaleon])]
  j_alta <- which(rel[i_peor, ] == 1)[which.max(tam_alta[rel[i_peor, ] == 1])]
  j_baja <- which(rel[i_peor, ] == 0)[which.max(tam_baja[rel[i_peor, ] == 0])]
  n_por_debajo <- sum(des[ok] < des[ok][i_peor])
  ej <- list(
    municipio = mun_ok$municipio[i_peor], departamento = mun_ok$departamento[i_peor],
    desercion = r10(des[ok][i_peor]),
    config_alta = cfg[j_alta], config_baja = cfg[j_baja],
    tam_clase_alta = as.integer(tam_alta[j_alta]), tam_clase_baja = as.integer(tam_baja[j_baja]),
    pct_clase_baja = r10(100 * tam_baja[j_baja] / sum(ok)), n_por_debajo = as.integer(n_por_debajo))
  si(tam_baja[j_baja] > 0.75 * sum(ok) && sum(cam_cuarto) == 0 && ej$config_alta == "quantile/k=3" &&
       ej$config_baja == "equal/k=3",
     "E3: la lectura dice que la clase más baja del ejemplo tiene a casi todos, y que con clases de un cuarto no queda ninguno")
  E$e3 <- list(
    titulo = "El mapa que quieras",
    modulos = c(1, 3, 4),
    enunciado = paste(
      "Con la deserción escolar municipal (`cap1_municipios.gpkg`; los nombres, en `cap2_municipios.gpkg`),",
      "clasifica con intervalos iguales, cuantiles, Fisher-Jenks y desviación estándar, y con k de 3 a 9",
      "clases. La clase relativa de un municipio es 0 si es la más baja y 1 si es la más alta.",
      "(a) Descarta las configuraciones que no entreguen las k clases pedidas: ¿cuántas quedan de las probadas?",
      "(b) ¿Cuántos municipios alcanzan la clase más alta en alguna, la más baja en alguna, y las dos?",
      "(c) Toma el municipio con más deserción entre los que alcanzan las dos. Para cada extremo, busca la",
      "configuración que lo pone en él junto a más municipios: ¿cuál es y cuántos hay en esa clase?",
      "(d) Repite (b), las tres cuentas, admitiendo solo clases extremas con a lo sumo un cuarto de los municipios. ¿Qué le",
      "exigirías a un titular que diga que un municipio está entre los mejores?"),
    pista = paste("Guarda una columna de clase relativa por configuración y toma el máximo y el mínimo de cada",
                  "fila. Antes de comparar, cuenta las clases que de verdad salieron: `length(brks) - 1`."),
    pasos = list(
      fila("(a) Configuraciones probadas (esquema por k)", n_probadas),
      fila("(a) Las que entregan las k clases pedidas", length(cfg)),
      fila("(b) Municipios que alcanzan la clase más alta en alguna", as.integer(sum(extremo_alto == 1))),
      fila("(b) Municipios que alcanzan la más baja en alguna", as.integer(sum(extremo_bajo == 0))),
      fila("(b) Municipios que alcanzan las dos", as.integer(sum(camaleon))),
      fila(sprintf("(c) El de más deserción: %s (%s), en %%", ej$municipio, ej$departamento), ej$desercion),
      fila("(c) Municipios en su clase más alta (cuantiles, k = 3)", ej$tam_clase_alta),
      fila("(c) Municipios en su clase más baja (iguales, k = 3)", ej$tam_clase_baja),
      fila("(d) Con clases de a lo sumo un cuarto: la más alta, la más baja, las dos",
           as.integer(c(sum(alta4), sum(baja4), sum(cam_cuarto))))),
    solucion = list(
      n = as.integer(sum(ok)), n_probadas = n_probadas, n_configuraciones = length(cfg),
      n_alcanza_alta = as.integer(sum(extremo_alto == 1)), n_alcanza_baja = as.integer(sum(extremo_bajo == 0)),
      n_camaleon = as.integer(sum(camaleon)), pct_camaleon = r10(100 * mean(camaleon)),
      n_camaleon_cuarto = as.integer(sum(cam_cuarto)),
      n_alta_cuarto = as.integer(sum(alta4)), n_baja_cuarto = as.integer(sum(baja4)),
      n_alta_cuarto_py = as.integer(sum(alta4_d)), n_baja_cuarto_py = as.integer(sum(baja4_d)), recorrido_medio = r10(mean(recorrido)),
      desercion_camaleones = list(min = r10(min(des[ok][camaleon])), max = r10(max(des[ok][camaleon]))),
      ejemplo = ej),
    lectura = paste(
      sprintf("Hay %d municipios que admiten las dos etiquetas extremas sin", sum(camaleon)),
      "cambiar una cifra, y la respuesta no termina ahí: falta mirar",
      sprintf("cuántos caben en cada clase. %s cae en la clase más alta con", ej$municipio),
      sprintf("cuantiles y k = 3, junto a %d municipios, y en la más baja con", ej$tam_clase_alta - 1L),
      sprintf("intervalos iguales y k = 3, junto a %d. Esa clase más baja es el %.0f %% de los", ej$tam_clase_baja - 1L, ej$pct_clase_baja),
      "municipios: estar en ella no es «estar entre los mejores», es estar con",
      sprintf("casi todos, y de hecho %d municipios tienen menos deserción que", ej$n_por_debajo),
      sprintf("él. Si por extrema se acepta solo una clase con un cuarto de los municipios como mucho, %d llegan", sum(alta4)),
      sprintf("a la alta, %d a la baja y ninguno a las dos.", sum(baja4)),
      "Los dos mapas están bien hechos, pero las dos frases no son igual de",
      "defendibles. El esquema y el k van en la leyenda, y quien diga «está en la clase más baja» tiene",
      "que decir también cuántos hay en ella. Con mapclassify, en Python, salen los mismos municipios",
      "con las dos etiquetas; en (d), en cambio, salen",
      sprintf("%d y %d, porque cierra los intervalos por el otro lado y las clases cambian de tamaño, y tampoco queda ninguno", sum(alta4_d), sum(baja4_d)),
      "en las dos. Las dos cuentas valen: por eso la leyenda dice también el programa."))

  # ===================================================================
  # E4 · módulo 5 · tres paletas que la tabla del módulo no trae
  # ===================================================================
  message("  E4 · paletas")
  mediana <- median(des[ok])
  dif <- des[ok] - mediana
  cortes <- c(-Inf, -2, -0.5, 0.5, 2, Inf)
  clase_dif <- cut(dif, cortes, right = FALSE, labels = FALSE)
  tam_dif <- as.integer(tabulate(clase_dif, 5))
  pal <- list(BrBG = brewer.pal(5, "BrBG"), PiYG = brewer.pal(5, "PiYG"), viridis = hcl.colors(5, "viridis"))
  lab <- function(h) methods::as(colorspace::hex2RGB(h), "LAB")@coords
  mide <- function(h) {
    L <- lab(h)[, 1]; Ld <- lab(colorspace::deutan(h, severity = 1))
    list(deut = r10(min(dist(Ld))), gris = r10(min(dist(L))),
         espejo_15 = r10(abs(L[1] - L[5])), espejo_24 = r10(abs(L[2] - L[4])), L = r10(L))
  }
  md <- lapply(pal, mide)
  vec <- function(k) vapply(md, function(z) z[[k]], numeric(1))
  si(tam_dif[1] + tam_dif[2] != tam_dif[4] + tam_dif[5] && all(tam_dif > 0),
     "E4: las cinco clases tienen municipios y los dos lados no son iguales")
  si(md$BrBG$espejo_15 < 3 && md$BrBG$espejo_24 < 3 && md$PiYG$espejo_24 < 6 && md$PiYG$espejo_15 > 10 &&
       md$PiYG$espejo_15 < 20 && md$viridis$espejo_15 > 40 && md$viridis$espejo_24 > 30,
     "E4: la lectura dice que en gris BrBG confunde los dos pares de espejos, PiYG el segundo y viridis ninguno")
  si(all(diff(md$viridis$L) > 0), "E4: viridis ya no sube de luminosidad")
  si(all(vec("deut")[c("BrBG", "PiYG")] > 10), "E4: la lectura dice que bajo deuteranopía las divergentes aún separan sus clases")
  E$e4 <- list(
    titulo = "Tres paletas que la tabla no trae",
    modulos = 5,
    enunciado = paste(
      "Un informe pinta la deserción de cada municipio (`cap1_municipios.gpkg`) menos la mediana de los",
      "municipios, con el signo como mensaje: peor o mejor que la mitad de los municipios. Las cinco clases tienen",
      "cortes en −2, −0.5, 0.5 y 2 puntos porcentuales (cada clase incluye su límite inferior). La versión web",
      "debe servir a un lector con deuteranopía y la impresa sale en gris. Hay tres candidatas de cinco colores:",
      "`BrBG` y `PiYG` de ColorBrewer y `viridis` (`hcl.colors(5, \"viridis\")`).",
      "(a) ¿Cuántos municipios caen en cada clase?",
      "(b) Para cada paleta, mide la distancia en CIELAB entre sus dos clases más parecidas bajo",
      "deuteranopía y en gris (solo L*).",
      "(c) En gris, ¿cuánto distan en L* las clases que son espejo, la 1 con la 5 y la 2 con la 4?",
      "(d) ¿Qué entregas para la web y qué para la imprenta?"),
    pista = paste("En gris solo queda L*: `dist()` sobre la primera columna. Los dos lados de una divergente",
                  "solo se distinguen en gris si sus espejos tienen luminosidades distintas."),
    pasos = list(
      fila("(a) Municipios en las clases 1 a 5", tam_dif),
      fila("(b) ΔE mínimo con deuteranopía: BrBG, PiYG, viridis", unname(vec("deut"))),
      fila("(b) ΔE mínimo en gris: BrBG, PiYG, viridis", unname(vec("gris"))),
      fila("(c) L* entre las clases 1 y 5: BrBG, PiYG, viridis", unname(vec("espejo_15"))),
      fila("(c) L* entre las clases 2 y 4: BrBG, PiYG, viridis", unname(vec("espejo_24"))),
      fila("(d) Web; imprenta", "BrBG o PiYG con la mediana rotulada; una secuencial o dos mapas")),
    solucion = list(mediana = r10(mediana), n = as.integer(sum(ok)), tam = tam_dif,
                    colores = pal, medidas = md),
    lectura = paste(
      "Las tres cumplen distinto. Bajo deuteranopía las dos divergentes aún separan sus clases, así que en",
      "la web sirven, con el punto medio rotulado «mediana». En gris el signo se pierde donde más importa:",
      sprintf("con BrBG la clase 1 y la 5 quedan a %s unidades de L* y la 2 y la 4 a %s, y con PiYG el extremo", f1(md$BrBG$espejo_15), f1(md$BrBG$espejo_24)),
      sprintf("aún se separa (%s) pero la 2 y la 4 quedan a %s: quien lee un gris intermedio no sabe si es peor", f1(md$PiYG$espejo_15), f1(md$PiYG$espejo_24)),
      "o mejor que la mediana. Viridis separa todo en gris porque su luminosidad sube de un extremo al",
      "otro, pero no tiene centro: el lector no ve dónde cambia el signo si la leyenda no lo marca. Para la",
      "imprenta se entrega una secuencial con la mediana escrita en la leyenda, o dos mapas, uno por signo,",
      "y se declara que los colores no llevan el signo por sí solos."))

  # ===================================================================
  # E5 · módulo 6 · el mapa con huecos
  # ===================================================================
  message("  E5 · el mapa con huecos")
  x <- mun$punt
  n_sin <- sum(!is.finite(x))
  br5 <- classInt::classIntervals(x[is.finite(x)], n = 5, style = "quantile")$brks
  camb <- function(k) as.integer(sum(
    classInt::findCols(classInt::classIntervals(x[is.finite(x)], n = k, style = "quantile")) !=
      classInt::findCols(classInt::classIntervals(x[is.finite(x)], n = k, style = "quantile", intervalClosure = "right"))))
  cb5 <- camb(5); cb6 <- camb(6)
  op <- tmap::tmap_options()
  si(identical(op$label.na, "Missing"), "E5: tmap ya no rotula los sin dato «Missing»")
  si(cb5 == 0 && cb6 == 1 && n_sin > 0, "E5: la lectura dice que con k = 5 no cambia nadie y con k = 6 cambia uno")
  E$e5 <- list(
    titulo = "El mapa con huecos",
    modulos = 6,
    enunciado = paste(
      "Vas a publicar el coropleto del puntaje global medio de Saber 11 por municipio (`s11_punt_medio`, de",
      sprintf("%s, en `cap1_municipios.gpkg`, sobre los polígonos de `cap2_municipios.gpkg`) con cinco clases de", anio_s11),
      "cuantiles, en tmap 4 y en GeoPandas.",
      "(a) Dibújalo primero sin decirle a ninguno de los dos programas nada sobre los municipios sin dato:",
      "¿qué hace cada uno con ellos?",
      "(b) ¿Cuántos municipios cambian de clase entre los dos programas con k = 5? ¿Y con k = 6?",
      "(c) Publícalo ahora, con una leyenda que declare la variable y el año, el esquema, el k, el programa y",
      "los municipios sin dato, y que no tape el mapa."),
    pista = paste("Une los dos archivos por `divipola` (texto). En GeoPandas, mira cuántos polígonos tiene la",
                  "capa dibujada y compara con las filas; prueba también `missing_kwds`."),
    pasos = list(
      fila("(a) Municipios que GeoPandas dibuja con color, sin pedir nada", as.integer(sum(is.finite(x)))),
      fila("(a) Municipios que deja en blanco, sin aviso", as.integer(n_sin)),
      fila("(a) Lo que tmap añade a la leyenda", "Missing"),
      fila("(b) Municipios que cambian de clase, k = 5", cb5),
      fila("(b) Municipios que cambian de clase, k = 6", cb6),
      fila("(c) Cortes de cuantiles, k = 5", r10(br5))),
    solucion = list(n = as.integer(nrow(mun)), n_con_dato = as.integer(sum(is.finite(x))), n_sin_dato = as.integer(n_sin),
                    etiqueta_tmap = op$label.na, cambian_k5 = cb5, cambian_k6 = cb6, cortes = r10(br5)),
    lectura = paste(
      "tmap pinta los sin dato de gris y les pone una entrada en la leyenda, «Missing»; GeoPandas, si no se",
      "le pide, no los dibuja: quedan huecos blancos sin una palabra en la",
      "leyenda. Con `missing_kwds` se pintan y se rotulan. Que los dos programas coincidan con k = 5 no dice",
      "que coincidirán siempre: con k = 6 cambia un municipio. La leyenda que se publica nombra la variable",
      sprintf("y el año (puntaje global medio, Saber 11 de %s), «cuantiles, k = 5», el programa, y una entrada", anio_s11),
      "«Sin estudiantes con puntaje» en un tono que no sea de la rampa, traducida: «Missing» no es una",
      "explicación para quien lee en español. Y va fuera del mapa: dejada donde la pone por omisión, la",
      "leyenda de GeoPandas cae sobre el norte del país y tapa municipios de La Guajira y del Caribe, que es",
      "otra forma de dejar huecos."))

  # ===================================================================
  # E6 · módulo 7 · cuánto vale un punto
  # ===================================================================
  message("  E6 · cuánto vale un punto")
  dp <- data.table::fread("entrega/datos/cap3_departamentos.csv", colClasses = c(cod_dep = "character"))
  cod <- substr(mun$divipola, 1, 2)
  a_dep <- tapply(area, cod, sum)
  nom <- tapply(mun$departamento, cod, function(z) z[1])
  dp[, `:=`(area = as.numeric(a_dep[cod_dep]), nombre = as.character(nom[cod_dep]))]
  si(nrow(dp) == 33 && !anyNA(dp$area), "E6: los 33 departamentos")
  VP <- c(500, 2000, 10000)
  cuenta <- lapply(VP, function(u) {
    k <- round(dp$n_est / u)
    list(valor = u, puntos = as.integer(sum(k)), sin_puntos = as.integer(sum(k == 0)))
  })
  chico <- dp[which.min(n_est)]
  factor_chico <- 10000 / chico$n_est
  dp <- dp[order(-area)]
  top5 <- dp[1:5]
  km2_por_punto <- function(cd) {
    z <- dp[cod_dep == cd]
    z$area / 1e6 / round(z$n_est / 2000)
  }
  bog <- dp[cod_dep == "11"]; ant <- dp[cod_dep == "05"]
  si(abs(bog$n_est - ant$n_est) / ant$n_est < 0.06 && ant$area > 30 * bog$area,
     "E6: la lectura compara Bogotá y Antioquia: estudiantes parecidos y área muy distinta")
  si(cuenta[[1]]$sin_puntos == 0 && cuenta[[2]]$sin_puntos > 0 && cuenta[[3]]$sin_puntos > cuenta[[2]]$sin_puntos,
     "E6: la lectura dice que con 500 nadie desaparece y con puntos más caros, sí")
  si(100 * sum(top5$area) / sum(dp$area) > 30 && 100 * sum(top5$n_est) / sum(dp$n_est) < 5,
     "E6: la lectura dice que los cinco más extensos ocupan mucho y tienen pocos estudiantes")
  si(D3$m7$dot_density$por_punto == 2000 && D3$m7$dot_density$n_puntos == cuenta[[2]]$puntos + cuenta[[2]]$sin_puntos &&
       D3$m7$dot_density$minimo$n_anadidos == cuenta[[2]]$sin_puntos,
     "E6: la lectura dice que el mapa del módulo 7 usa 2000 por punto y pone al menos uno por departamento")
  E$e6 <- list(
    titulo = "Cuánto vale un punto",
    modulos = 7,
    enunciado = paste(
      "Vas a dibujar un dot density de los estudiantes de Saber 11 por departamento",
      "(`cap3_departamentos.csv`, columna `n_est`; las áreas, disolviendo `cap2_municipios.gpkg`, en el",
      "CRS que trae, cuya unidad es el metro). Los puntos de un departamento son `n_est` dividido por el",
      "valor del punto, redondeado al entero.",
      sprintf("(a) Con %s, %s y %s estudiantes por punto, ¿cuántos puntos se dibujan y cuántos departamentos", mil(500), mil(2000), mil(10000)),
      "se quedan sin ninguno?",
      sprintf("(b) Para que nadie desaparezca alguien pone como mínimo un punto. Con %s por punto, ¿cuántas veces", mil(10000)),
      "más estudiantes representa ese punto que los que tiene el departamento con menos estudiantes?",
      sprintf("(c) Con %s por punto,", mil(2000)), "¿cuántos km² hay por punto en Antioquia y en Bogotá, y cuántos estudiantes",
      "tiene cada uno? ¿Qué muestra el mapa?",
      "(d) Los cinco departamentos más extensos, ¿qué parte del área y de los estudiantes reúnen? ¿Qué valor",
      "de punto publicarías y qué dirías en el pie?"),
    pista = paste("Disuelve los municipios por los dos primeros caracteres de `divipola` y mide con `st_area()`.",
                  "No olvides que un mapa de puntos dibuja puntos por superficie."),
    pasos = list(
      fila(sprintf("(a) Puntos con %s, %s y %s por punto", mil(500), mil(2000), mil(10000)), vapply(cuenta, function(z) z$puntos, integer(1))),
      fila("(a) Departamentos sin ningún punto", vapply(cuenta, function(z) z$sin_puntos, integer(1))),
      fila(sprintf("(b) Estudiantes de %s", chico$nombre), as.integer(chico$n_est)),
      fila(sprintf("(b) Veces que el punto mínimo exagera, con %s", mil(10000)), r10(factor_chico)),
      fila("(c) km² por punto: Antioquia y Bogotá", r10(c(km2_por_punto("05"), km2_por_punto("11")))),
      fila("(c) Estudiantes: Antioquia y Bogotá", as.integer(c(ant$n_est, bog$n_est))),
      fila("(d) Parte del área y de los estudiantes de los cinco más extensos, en %",
           r10(c(100 * sum(top5$area) / sum(dp$area), 100 * sum(top5$n_est) / sum(dp$n_est))))),
    solucion = list(n_departamentos = 33L, barrido = cuenta, pequeno = list(nombre = chico$nombre, n = as.integer(chico$n_est)),
                    factor_pequeno = r10(factor_chico), km2_antioquia = r10(km2_por_punto("05")),
                    km2_bogota = r10(km2_por_punto("11")), n_antioquia = as.integer(ant$n_est), n_bogota = as.integer(bog$n_est),
                    mas_extensos = top5$nombre, pct_area = r10(100 * sum(top5$area) / sum(dp$area)),
                    pct_estudiantes = r10(100 * sum(top5$n_est) / sum(dp$n_est))),
    lectura = paste(
      "Antioquia y Bogotá tienen casi los mismos estudiantes y, por tanto, casi los mismos puntos, pero en",
      "Bogotá se amontonan en una superficie muy pequeña. Lo que salta a la vista es la densidad; la cantidad",
      "está en el número de puntos, que habría que contar. Los cinco departamentos más",
      sprintf("extensos (%s) ocupan el %s %% del área y reúnen el %s %% de los estudiantes: casi un desierto de", paste(top5$nombre, collapse = ", "),
              f1(100 * sum(top5$area) / sum(dp$area)), f1(100 * sum(top5$n_est) / sum(dp$n_est))),
      "puntos, que es la lectura correcta si la pregunta es dónde se concentran. Subir el valor del punto",
      "quita ruido visual y a la vez borra departamentos; y forzar un punto mínimo los hace aparecer a costa",
      sprintf("de representar, con %s por punto, hasta %s veces lo que hay. Una elección defendible es el punto que no deje ninguno", mil(10000), f1(factor_chico)),
      sprintf("en cero (de los tres, el de %s) y un pie que diga el valor del punto, que los puntos van al azar", mil(500)),
      "dentro de cada departamento y que la semilla es la declarada; para comparar cantidades entre",
      sprintf("departamentos, símbolos proporcionales o una tabla. El mapa del módulo 7 usa %s y pone al menos un", mil(2000)),
      "punto en cada departamento: es la opción de (b), y el pie de ese mapa lo dice."))

  # ===================================================================
  # E7 · módulo 8 · lo que la secretaría dice con 33 departamentos
  # ===================================================================
  message("  E7 · escala")
  y <- mun[is.finite(mun$desercion) & is.finite(mun$punt), ]
  y$dep <- substr(y$divipola, 1, 2)
  ag <- aggregate(y[, c("desercion", "punt")], by = list(dep = y$dep), FUN = mean)
  nivel <- function(a) {
    ct <- cor.test(a$desercion, a$punt)
    list(n = as.integer(nrow(a)), r = r10(ct$estimate), lo = r10(ct$conf.int[1]), hi = r10(ct$conf.int[2]),
         spearman = r10(cor(a$desercion, a$punt, method = "spearman")))
  }
  nm_ <- nivel(y); nd_ <- nivel(ag)
  loo <- vapply(seq_len(nrow(ag)), function(i) cor(ag$desercion[-i], ag$punt[-i]), numeric(1))
  si(nm_$hi < 0 && nd_$lo < 0 && nd_$hi > 0 && abs(nd_$r) > abs(nm_$r),
     "E7: la lectura dice que la departamental es mayor en magnitud y su intervalo sí contiene el cero")
  si(min(loo) < 0 && max(loo) < 0 && max(loo) - min(loo) > 0.15, "E7: la lectura dice que quitar un departamento la mueve mucho sin cambiar el signo")
  E$e7 <- list(
    titulo = "Lo que la secretaría dice con 33 departamentos",
    modulos = 8,
    enunciado = paste(
      "Una secretaría quiere escribir «donde hay más deserción, los estudiantes puntúan menos». Con",
      "`cap1_municipios.gpkg`, correlaciona `desercion` (la deserción de cada municipio, MEN) con",
      sprintf("`s11_punt_medio` (su puntaje global medio de Saber 11, de %s, otro año) usando los municipios con los", anio_s11),
      "dos datos, primero entre municipios y después entre departamentos, donde el valor de un departamento es",
      "la media simple de sus municipios (cada municipio cuenta una vez, porque el archivo no trae la",
      "matrícula).",
      "(a) Las correlaciones de Pearson y de Spearman en los dos niveles.",
      "(b) El intervalo del 95 % de la de Pearson en cada nivel (`cor.test` en R).",
      "(c) Repite la departamental quitando un departamento cada vez: ¿entre qué valores se mueve?",
      "(d) ¿Qué frase dejarías escribir?"),
    pista = paste("Los dos primeros dígitos de `divipola` son el departamento. Con 33 puntos, mira el intervalo",
                  "antes de mirar la magnitud."),
    pasos = list(
      fila("(a) Pearson entre municipios y entre departamentos", r10(c(nm_$r, nd_$r))),
      fila("(a) Spearman entre municipios y entre departamentos", r10(c(nm_$spearman, nd_$spearman))),
      fila("(b) Intervalo del 95 % entre municipios", r10(c(nm_$lo, nm_$hi))),
      fila("(b) Intervalo del 95 % entre departamentos", r10(c(nd_$lo, nd_$hi))),
      fila("(c) Departamental sin uno cada vez: mínimo y máximo", r10(c(min(loo), max(loo)))),
      fila("(d) Municipios y departamentos en la cuenta", as.integer(c(nm_$n, nd_$n)))),
    solucion = list(municipal = nm_, departamental = nd_, loo_min = r10(min(loo)), loo_max = r10(max(loo))),
    lectura = paste(
      "Al agregar, la cifra se hace mayor en magnitud y a la vez menos segura: entre departamentos el",
      "intervalo incluye el cero y quitar uno solo la mueve bastante. Lo que se puede escribir es la cifra",
      sprintf("municipal, con su intervalo (r = %s, de %s a %s): «los municipios con más deserción tienden a tener", f3(nm_$r), f3(nm_$lo), f3(nm_$hi)),
      "un puntaje medio algo menor», con su débil tamaño a la vista. No se puede escribir que los estudiantes",
      "que desertan puntúen menos, ni que la deserción cause el puntaje: son promedios de unidades, de dos años",
      "distintos, y además el intervalo de `cor.test` supone unidades independientes, cosa que en datos con",
      "vecindad no está garantizada."))

  # ===================================================================
  # E8 · módulo 9 · a quién le toca el programa
  # ===================================================================
  message("  E8 · zonificación")
  nb <- suppressWarnings(spdep::read.gal("entrega/datos/cap1_municipios_reina.gal", override.id = TRUE))
  si(length(nb) == nrow(mun), "el grafo publicado no es el de los 1 122 municipios")
  i_s <- match(mun$divipola, s$divipola)
  nn <- s$n[i_s]; pp <- s$punt[i_s]
  crecer <- function(k) {
    n <- length(nb); z <- rep(NA_integer_, n)
    sem <- sample(n, k); z[sem] <- seq_len(k)
    fr <- lapply(seq_len(k), function(j) { v <- nb[[sem[j]]]; v[v > 0 & is.na(z[v])] })
    repeat {
      vivos <- which(vapply(fr, length, integer(1)) > 0)
      if (!length(vivos)) break
      for (j in sample(vivos)) {
        cand <- fr[[j]][is.na(z[fr[[j]]])]
        if (!length(cand)) { fr[[j]] <- integer(0); next }
        i <- cand[sample.int(length(cand), 1)]; z[i] <- j
        nv <- nb[[i]]; nv <- nv[nv > 0]
        fr[[j]] <- unique(c(setdiff(fr[[j]], i), nv[is.na(z[nv])]))
      }
    }
    z
  }
  cubre <- function(z) {
    dt <- data.table(z = z, n = nn, p = pp)[!is.na(z) & !is.na(p)]
    ag <- dt[, .(p = sum(n * p) / sum(n)), by = z][order(p, z)]
    !is.na(z) & z %in% ag$z[1:5]
  }
  z_dep <- as.integer(factor(substr(mun$divipola, 1, 2)))
  cub_dep <- cubre(z_dep)
  dep_elegidos <- unique(mun$departamento[cub_dep])
  SEM_E8 <- 3126L; N_EJ <- 200L
  veces <- function(semilla, n_rep = N_EJ) {
    set.seed(semilla)
    rowSums(vapply(seq_len(n_rep), function(i) cubre(crecer(33L)), logical(length(nb))))
  }
  frac <- veces(SEM_E8) / N_EJ
  n_cub <- sum(cub_dep)
  directo <- order(pp, mun$divipola, na.last = NA)[seq_len(n_cub)]
  resumen <- function(f) list(al_menos_una = as.integer(sum(f > 0)), mas_de_mitad = as.integer(sum(f > 0.5)),
                             dep_mas_de_mitad = as.integer(sum(cub_dep & f > 0.5)))
  r8 <- resumen(frac)
  comun <- sum(cub_dep[directo])
  # N3: la unión crece con el número de sorteos, y la cuenta que sostiene la lectura se mira con otras semillas.
  N_MAS <- 1000L; SEMILLAS_E8 <- 1:20
  al_mas <- as.integer(sum(veces(SEM_E8, N_MAS) > 0))
  otras <- vapply(SEMILLAS_E8, function(z) as.integer(sum(cub_dep & veces(z) / N_EJ > 0.5)), integer(1))
  pocos <- as.integer(sum(nn[directo] < 30))
  si(al_mas > r8$al_menos_una && max(otras) < n_cub / 2 && pocos > 0,
     "E8: la lectura dice que la unión crece con los sorteos, que en ninguna semilla salen en más de la mitad ni la mitad de los departamentales y que hay elegidos con menos de 30")
  est <- function(sel) 100 * sum(nn[sel], na.rm = TRUE) / sum(nn, na.rm = TRUE)
  si(r8$al_menos_una > 2 * n_cub && r8$dep_mas_de_mitad < n_cub && comun < n_cub,
     "E8: la lectura dice que el trazado cambia mucho a quién se cubre y que focalizar por municipio elige otros")
  si(length(dep_elegidos) == 5L, "E8: los cinco departamentos elegidos")
  E$e8 <- list(
    titulo = "A quién le toca el programa",
    modulos = 9,
    enunciado = paste(
      "Un programa de refuerzo cubrirá las 5 zonas con menor puntaje global medio de Saber 11, y dentro de",
      "cada una a todos sus municipios. El puntaje de una zona es la media de sus municipios ponderada por",
      "sus estudiantes (`cap3_municipios_conteo_puntaje.csv`; un municipio sin estudiantes no aporta a la",
      "media, pero se cubre si su zona entra). Las zonas pueden ser los 33 departamentos o particiones en 33",
      "zonas contiguas, que se hacen crecer desde semillas al azar sobre `cap1_municipios_reina.gal` (la",
      "vecindad de reina): cada partición empieza con 33 municipios elegidos al azar como semillas y, en cada",
      "ronda, las zonas que todavía tienen vecinos libres, recorridas en orden al azar, suman cada una un",
      "vecino libre al azar, hasta que ninguna puede crecer; los municipios a los que no llega ninguna no",
      "entran en ninguna zona.",
      sprintf("Haz %d particiones con `set.seed(%d)`.", N_EJ, SEM_E8),
      "(a) Con los departamentos, ¿cuáles entran, cuántos municipios cubre y qué parte de los estudiantes?",
      "(b) Entre las particiones, ¿cuántos municipios quedan cubiertos al menos una vez, y cuántos en más de",
      "la mitad? De los que cubren los departamentos, ¿cuántos quedan cubiertos en más de la mitad?",
      "(c) Si en vez de zonas se eligen tantos municipios como cubren los departamentos, tomando los de menor",
      "puntaje propio, ¿cuántos coinciden con los departamentales y cuántos tienen menos de 30 estudiantes?",
      "(d) ¿Qué le pedirías a quien focaliza?"),
    pista = paste("Escribe una función que, dada la zona de cada municipio, devuelva un vector lógico de",
                  "cubiertos; súmalo sobre las particiones y divide. Las cifras exactas de (b) dependen de la",
                  "secuencia de sorteos: la del código de la solución."),
    pasos = list(
      fila("(a) Departamentos que entran", paste(dep_elegidos, collapse = "; ")),
      fila("(a) Municipios que cubre y % de estudiantes", list(as.integer(n_cub), r10(est(cub_dep)))),
      fila("(b) Cubiertos al menos una vez, y en más de la mitad", as.integer(c(r8$al_menos_una, r8$mas_de_mitad))),
      fila("(b) De los departamentales, en más de la mitad de las particiones", r8$dep_mas_de_mitad),
      fila("(c) Por puntaje propio: coinciden con los departamentales, y con menos de 30 estudiantes",
           as.integer(c(comun, pocos))),
      fila("(c) Estudiantes de los elegidos por puntaje propio, en %", r10(est(seq_along(nn) %in% directo))),
      fila("(d) Lo que se le pide", "declarar la unidad; por municipio, con umbral o intervalo")),
    solucion = c(list(n_replicas = N_EJ, semilla = SEM_E8, n_zonas = 33L, departamentos = dep_elegidos,
                      n_cubiertos = as.integer(n_cub), pct_estudiantes = r10(est(cub_dep)),
                      comunes_directo = as.integer(comun), pocos_directo = pocos,
                      al_menos_una_mas = al_mas, n_replicas_mas = N_MAS, semillas_otras = length(SEMILLAS_E8),
                      dep_mitad_min = min(otras), dep_mitad_max = max(otras), pct_estudiantes_directo = r10(est(seq_along(nn) %in% directo))), r8),
    lectura = paste(
      "Los mismos puntajes eligen municipios muy distintos según dónde pasen las fronteras. En",
      sprintf("%d particiones quedan cubiertos al menos una vez %s municipios; esa unión crece con el número de", N_EJ, mil(r8$al_menos_una)),
      sprintf("sorteos (en %s son %s), así que no es la cifra en la que apoyarse. La que sostiene la conclusión es", mil(N_MAS), mil(al_mas)),
      sprintf("que de los %d municipios departamentales solo %d quedan cubiertos en más de la mitad de las", n_cub, r8$dep_mas_de_mitad),
      sprintf("particiones; con las semillas 1 a %d esa cuenta va de %d a %d.", length(SEMILLAS_E8), min(otras), max(otras)),
      "Ninguna partición es «la» correcta, y los departamentos tampoco: tienen a su favor que ya existen y que",
      "alguien los administra. A quien focaliza se le pide que declare la unidad y muestre cómo cambia la",
      "lista con otra. Si la ayuda puede ir a un municipio suelto, focalizar por municipio evita elegir",
      "fronteras, pero no el problema del tamaño: el puntaje medio de un municipio con pocos estudiantes es",
      sprintf("poco estable (módulo 2 y ejercicio 1), y de los %d así elegidos %d tienen menos de 30. Hace falta", n_cub, pocos),
      sprintf("un umbral o un intervalo, declarado. Esa lista solo comparte %d municipios con la departamental:", comun),
      "responde otra pregunta."))

  # ===================================================================
  # E9 · módulo 10 · dentro y entre municipios
  # ===================================================================
  message("  E9 · dentro y entre")
  ve <- lee("cap3_saber11_submuestra.csv")
  ve <- ve[!is.na(estrato) & !is.na(punt_global)]
  ve[, `:=`(n = .N, mx = mean(estrato), my = mean(punt_global)), by = divipola]
  em <- unique(ve[, .(divipola, n, mx, my)])
  r_ind <- cor(ve$estrato, ve$punt_global)
  r_dentro <- cor(ve$estrato - ve$mx, ve$punt_global - ve$my)
  ct_e <- cor.test(em$mx, em$my)
  r_pond <- stats::cov.wt(cbind(em$mx, em$my), wt = em$n, cor = TRUE)$cor[1, 2]
  unos <- sum(em$n == 1)
  grandes <- em[n >= 20]
  rg <- vapply(grandes$divipola, function(z) { q <- ve[divipola == z]; cor(q$estrato, q$punt_global) }, numeric(1))
  si(ct_e$conf.int[1] < 0 && ct_e$conf.int[2] > 0 && r_dentro > 0 && r_dentro < r_ind && r_pond > r_ind &&
       unos > 0.3 * nrow(em) && sum(rg > 0) > 0.6 * length(rg) && min(rg) < 0,
     "E9: la lectura dice que dentro hay relación positiva débil, que la media municipal simple no se distingue y que hay municipios en contra")
  neg <- grandes$divipola[rg < 0]
  si(length(neg) > 0 && all(vapply(neg, function(z) { q <- ve[divipola == z]; ci <- cor.test(q$estrato, q$punt_global)$conf.int
                                                      ci[1] < 0 && ci[2] > 0 }, TRUE)),
     "E9: la lectura dice que las correlaciones negativas de los municipios grandes no se distinguen de cero")
  # 🟡3: la ponderada del módulo 10 usa la cohorte entera. ¿Produce el submuestreo solo esa bajada? Se mide.
  crudo <- data.table::fread("datos/crudo/saber11_20224.csv", encoding = "UTF-8", showProgress = FALSE,
                             select = c("estu_estadoinvestigacion", "cole_cod_mcpio_ubicacion", "fami_estratovivienda", "punt_global"))
  crudo <- crudo[estu_estadoinvestigacion == "PUBLICAR" & !is.na(cole_cod_mcpio_ubicacion) & !is.na(punt_global) &
                   fami_estratovivienda %chin% paste("Estrato", 1:6),
                 .(divipola = cole_cod_mcpio_ubicacion, estrato = as.integer(substr(fami_estratovivienda, 9, 9)), punt_global)]
  pond <- function(v) { z <- v[, .(n = .N, x = mean(estrato), y = mean(punt_global)), by = divipola]
                        stats::cov.wt(cbind(z$x, z$y), wt = z$n, cor = TRUE)$cor[1, 2] }
  r_cohorte <- pond(crudo)
  si(abs(r_cohorte - D3$m11$estrato$r_ponderada) < 1e-6, "E9: la cohorte de aquí no es la del módulo")
  N_SUB <- 500L
  set.seed(SEMILLA)
  subm <- vapply(seq_len(N_SUB), function(i) pond(crudo[sample.int(nrow(crudo), nrow(ve))]), numeric(1))
  q_sub <- unname(quantile(subm, c(0.025, 0.975)))
  si(q_sub[2] < r_cohorte - 0.1 && r_pond >= q_sub[1] && r_pond <= q_sub[2],
     "E9: la lectura dice que submuestrear basta para bajar la ponderada y que la de la submuestra está en ese rango")
  E$e9 <- list(
    titulo = "Dentro y entre municipios",
    modulos = 10,
    enunciado = paste(
      "Con la submuestra de Saber 11 (`cap3_saber11_submuestra.csv`: un estudiante por fila, con el municipio",
      "de su colegio, el estrato de su vivienda y su puntaje global), un informe pregunta si un estudiante de",
      "estrato más alto puntúa más.",
      "(a) La correlación de estrato y puntaje entre estudiantes.",
      "(b) La de las medias municipales, contando cada municipio una vez, con su intervalo del 95 %, y",
      "ponderando cada municipio por sus estudiantes.",
      "(c) La correlación dentro de los municipios: resta a cada estudiante la media de su municipio en las dos",
      "variables y correlaciona lo que queda. ¿Cuántos municipios tienen un solo estudiante y por tanto no",
      "aportan nada a esta cuenta?",
      "(d) En los municipios con al menos 20 estudiantes, calcula la correlación dentro de cada uno: ¿cuántas",
      "son positivas y entre qué valores van?",
      "(e) ¿Cuál de estas cifras responde la pregunta del informe?"),
    pista = paste("`group_by()` o `ave()` para las medias municipales. Para un municipio de un estudiante, la",
                  "desviación con su propia media es cero en las dos variables."),
    pasos = list(
      fila("(a) Entre estudiantes", r10(r_ind)),
      fila("(b) Entre municipios, cada uno una vez", r10(ct_e$estimate)),
      fila("(b) Intervalo del 95 %", r10(ct_e$conf.int)),
      fila("(b) Entre municipios, ponderando por estudiantes", r10(r_pond)),
      fila("(c) Dentro de los municipios", r10(r_dentro)),
      fila("(c) Municipios con un solo estudiante, de todos", as.integer(c(unos, nrow(em)))),
      fila("(d) Municipios con 20 o más estudiantes: positivas, de todas", as.integer(c(sum(rg > 0), length(rg)))),
      fila("(d) La menor y la mayor de esas correlaciones", r10(range(rg))),
      fila("(e) La que responde", "la de (a), o la de (c) entre quienes comparten municipio")),
    solucion = list(n_estudiantes = as.integer(nrow(ve)), n_municipios = as.integer(nrow(em)), r_individuo = r10(r_ind),
                    r_municipio = r10(ct_e$estimate), ic = r10(ct_e$conf.int), r_ponderada = r10(r_pond),
                    r_dentro = r10(r_dentro), n_con_un_estudiante = as.integer(unos), umbral_grandes = 20L,
                    n_submuestras = N_SUB, sub_lo = r10(q_sub[1]), sub_hi = r10(q_sub[2]),
                    n_grandes = as.integer(length(rg)), n_grandes_positivas = as.integer(sum(rg > 0)),
                    r_min_grandes = r10(min(rg)), r_max_grandes = r10(max(rg))),
    lectura = paste(
      "La pregunta es sobre estudiantes, así que la contesta una cuenta entre estudiantes: la de (a) o, si",
      "se quiere comparar a quienes comparten municipio, la de (c), que deja fuera las diferencias entre",
      "municipios y sigue siendo positiva y débil. Las de (b) hablan de municipios: una vez cada uno no se",
      "distingue de cero; ponderando por estudiantes sale más alta que entre estudiantes, y ninguna de las dos",
      sprintf("contesta lo preguntado. En %d de los %d municipios grandes la correlación sale negativa; con", sum(rg < 0), length(rg)),
      "tan pocos estudiantes ninguna de esas se distingue de cero, así que no prueban una relación contraria,",
      "solo que la positiva no se ve en cada municipio. La ponderada no se compara con la del módulo 10, que",
      sprintf("usa la cohorte entera y es bastante más alta. Submuestrear basta para esa bajada: en %d submuestras al azar de %s estudiantes de esa", N_SUB, mil(nrow(ve))),
      sprintf("cohorte, el 95 %% central de la ponderada va de %s a %s. Ninguna de las cifras dice por qué: el estrato y el", f2(q_sub[1]), f2(q_sub[2])),
      "puntaje comparten muchas cosas que aquí no se miden."))

  # ===================================================================
  # E10 · módulo 11 · lo que el mapa deja en blanco
  # ===================================================================
  message("  E10 · en blanco")
  sin_p <- !is.finite(mun$punt); sin_d <- !is.finite(mun$desercion)
  pct_area <- function(m) 100 * sum(area[m]) / sum(area)
  xv <- mun$punt; z0 <- xv; z0[sin_p] <- 0
  clase_q <- function(v) classInt::findCols(classInt::classIntervals(v, n = 5, style = "quantile"))
  clase_e <- function(v) classInt::findCols(classInt::classIntervals(v, n = 5, style = "equal"))
  cambia <- function(f) as.integer(sum(f(xv[!sin_p]) != f(z0)[!sin_p]))
  q_camb <- cambia(clase_q); e_camb <- cambia(clase_e)
  clase_huecos <- as.integer(sort(unique(clase_q(z0)[sin_p])))
  media <- c(mean(xv, na.rm = TRUE), mean(z0))
  si(identical(clase_huecos, 1L) && e_camb > 0.9 * sum(!sin_p) && q_camb > 0 && q_camb < 50 &&
       pct_area(sin_p) > 3 && pct_area(sin_d) < 1,
     "E10: la lectura dice que un cero manda los huecos a la clase más baja y mueve las clases de los demás")
  si(!any(mun$divipola[sin_p] %in% s$divipola) && all(mun$divipola[!sin_p] %in% s$divipola),
     "E10: la lectura dice que no tienen puntaje porque no hay estudiantes con puntaje en ellos")
  E$e10 <- list(
    titulo = "Lo que el mapa deja en blanco",
    modulos = 11,
    enunciado = paste(
      "Vas a publicar un mapa nacional del puntaje global medio por municipio (`s11_punt_medio`, en",
      "`cap1_municipios.gpkg`), al lado de uno de deserción (`desercion`). Las áreas salen de",
      "`cap2_municipios.gpkg`. A algunos municipios les falta el dato.",
      "(a) ¿Qué porcentaje del área del país queda sin color en cada mapa?",
      "(b) Alguien rellena con 0 los puntajes que faltan antes de clasificar en cinco clases. Con cuantiles y",
      "con intervalos iguales, ¿cuántos de los municipios que sí tienen puntaje cambian de clase? ¿En qué",
      "clase caen los rellenados?",
      "(c) ¿Cuánto cambia la media de los puntajes municipales al rellenar con 0?",
      "(d) Escribe la nota que acompaña el mapa."),
    pista = paste("Compara las clases solo sobre los municipios con dato, antes y después de rellenar.",
                  "Un 0 estira el recorrido de los intervalos iguales."),
    pasos = list(
      fila("(a) Área sin color en el mapa de puntaje y en el de deserción, en %", r10(c(pct_area(sin_p), pct_area(sin_d)))),
      fila("(b) Cambian de clase con cuantiles", q_camb),
      fila("(b) Cambian de clase con intervalos iguales", e_camb),
      fila("(b) Clase de cuantiles en la que caen los rellenados", clase_huecos),
      fila("(b) Municipios en la clase 1 de cuantiles, sin y con relleno",
           as.integer(c(sum(clase_q(xv[!sin_p]) == 1), sum(clase_q(z0) == 1)))),
      fila("(c) Media municipal: sin rellenar y rellenando con 0", r10(media)),
      fila("(d) La nota dice", "cuántos faltan, por qué, y que el blanco es área y no personas")),
    solucion = list(pct_area_puntaje = r10(pct_area(sin_p)), pct_area_desercion = r10(pct_area(sin_d)),
                    cambian_cuantiles = q_camb, cambian_iguales = e_camb, clase_huecos = clase_huecos,
                    media_sin = r10(media[1]), media_con = r10(media[2]), n_con_dato = as.integer(sum(!sin_p)),
                    clase1_sin = as.integer(sum(clase_q(xv[!sin_p]) == 1)), clase1_con = as.integer(sum(clase_q(z0) == 1))),
    lectura = paste(
      "Rellenar con 0 afirma que esos municipios sacaron la peor nota posible: caen en la clase más baja,",
      "que es la que un titular lee como «los peores», y de paso cambian de clase otros municipios:",
      sprintf("%d con cuantiles y %s de %s con intervalos iguales, porque el 0 estira el recorrido.", q_camb, mil(e_camb), mil(sum(!sin_p))),
      "Dejarlos sin color es correcto si se dice: el hueco",
      sprintf("de puntaje ocupa el %s %% del área, así que no es un detalle del borde. La nota dice cuántos municipios", f1(pct_area(sin_p))),
      "quedan sin dato, por qué (no hay estudiantes con puntaje en ellos en la cohorte), que no puntúan ni bien",
      "ni mal, y que el blanco mide territorio y no personas: una zona grande sin color no dice cuánta gente vive en ella."))

  cap3 <- list(
    capitulo = 3,
    titulo = "Cartografía estadística y el MAUP",
    # `Sys.Date()` y no `Sys.time()`: igual que los capítulos 1 y 2, para que la prueba de reproducibilidad
    # solo encuentre la fecha.
    generado = format(Sys.Date()),
    semilla = SEMILLA, semilla_e8 = SEM_E8,
    ejercicios = list(E$e1, E$e2, E$e3, E$e4, E$e5, E$e6, E$e7, E$e8, E$e9, E$e10))
  txt3 <- jsonlite::toJSON(cap3, auto_unbox = TRUE, digits = 10, null = "null", na = "null")
  if (grepl('"NA"', txt3, fixed = TRUE))
    stop("cap3_soluciones.json: hay NA escritos como la cadena \"NA\"")
  writeLines(txt3, file.path(SALIDAS, "cap3_soluciones.json"), useBytes = TRUE)
  message(sprintf("  cap3_soluciones.json: %.1f KB",
                  file.size(file.path(SALIDAS, "cap3_soluciones.json")) / 1024))
  for (i in seq_along(cap3$ejercicios)) {
    message(sprintf("== E%d %s", i, cap3$ejercicios[[i]]$titulo))
    for (p in cap3$ejercicios[[i]]$pasos) message("   ", p$paso, " = ", paste(unlist(p$valor), collapse = " | "))
  }
  invisible(E)
}

# =====================================================================
solucion_cap4 <- function() {
  message("Capítulo 4 · los once ejercicios guiados")
  suppressPackageStartupMessages({
    library(sf); library(spatstat); library(spatstat.data)
  })
  source(file.path(AQUI, "puntual.R"))   # PPP_CORR
  E <- list()

  # R5 · T5.2: todo lo que un ejercicio lee está en `entrega/datos/`, que es lo que tiene quien lo hace desde el
  # sitio (el 8 no lee nada: sus seis puntos van en el enunciado). Cada afirmación de una lectura que dependa del
  # dato o de un paquete lleva su stop(). Ninguno usa Fest(), Jest() ni distmap() de un ppp.
  si <- function(cond, que) if (!isTRUE(cond)) stop(que, call. = FALSE)
  fila <- function(paso, valor) list(paso = paso, valor = valor)
  fk <- function(x, d) sprintf(paste0("%.", d, "f"), x)
  f1 <- function(x) fk(x, 1); f2 <- function(x) fk(x, 2); f3 <- function(x) fk(x, 3); f4 <- function(x) fk(x, 4)
  junta <- function(x) paste(x, collapse = " · ")
  menos <- function(x) gsub("-", "\u2212", x, fixed = TRUE)          # el signo menos tipográfico
  mil <- function(x) format(round(x), big.mark = "\u202f", trim = TRUE, scientific = FALSE)
  uno <- function(titulo, modulos, enunciado, pista, pasos, solucion, lectura)
    list(titulo = titulo, modulos = I(as.integer(modulos)), enunciado = enunciado, pista = pista, pasos = pasos,
         solucion = solucion, lectura = lectura)

  sedes <- st_read("entrega/datos/taller2_sedes.gpkg", quiet = TRUE)
  ventana <- function(f) as.owin(st_geometry(st_read(file.path("entrega/datos", f), quiet = TRUE)))
  URB <- ventana("cap4_ventana_urbana.gpkg")
  DC  <- ventana("cap4_ventana_dc.gpkg")
  XY  <- st_coordinates(sedes)
  dentro_de <- function(xy, w) inside.owin(xy[, 1], xy[, 2], w)
  reg <- read.csv("entrega/datos/cap4_regimenes.csv")
  patron <- function(nm) reg[reg$patron == nm, ]
  R_ing <- function(p, w = Window(p)) mean(nndist(p)) * 2 * sqrt(npoints(p) / area.owin(w))
  ofi <- XY[sedes$sector == "Oficial", ]

  # -------------------------------------------------------------------
  # E1 · módulo 1 · la ventana
  # -------------------------------------------------------------------
  message("  E1 · la ventana de las sedes oficiales")
  casco <- convexhull.xy(ofi[, 1], ofi[, 2])
  W1 <- list(urbana = URB, distrito = DC, convexa = casco)
  v1 <- lapply(W1, function(w) { n <- sum(dentro_de(ofi, w)); A <- area.owin(w) / 1e6
                                 list(n = n, area_km2 = r10(A), lambda_km2 = r10(n / A)) })
  fuera_dc_km2 <- r10((area.owin(casco) - area.owin(intersect.owin(casco, DC))) / 1e6)
  razon <- r10(area.owin(casco) / area.owin(DC))
  si(v1$convexa$n == nrow(ofi), "E1: la envolvente convexa ya no contiene todas las oficiales")
  si(nrow(ofi) > v1$distrito$n, "E1: ya no hay oficiales fuera del D.C.")
  si(v1$convexa$area_km2 > v1$distrito$area_km2 && fuera_dc_km2 > 0,
     "E1: la envolvente ya no abarca más área que el D.C. ni suelo fuera de él")
  veces <- v1$urbana$lambda_km2 / v1$distrito$lambda_km2
  si(veces > 3.5 && veces < 4.5, "E1: la lectura dice que la cifra del Distrito es unas cuatro veces menor")
  est1 <- length(unique(sedes$dane_est[sedes$sector == "Oficial"][dentro_de(ofi, URB)]))
  lam_est1 <- est1 / v1$urbana$area_km2
  si(est1 < v1$urbana$n, "E1: ya no hay establecimientos con más de una sede")
  E$e1 <- uno("La ventana de las sedes oficiales", 1,
    paste("Las sedes oficiales son las filas de `taller2_sedes.gpkg` con `sector == \"Oficial\"` (EPSG:9377,",
          "metros). Calcula su intensidad, en sedes por km², con tres ventanas: el perímetro urbano",
          "(`cap4_ventana_urbana.gpkg`), el Distrito Capital (`cap4_ventana_dc.gpkg`) y la envolvente convexa de las",
          "propias sedes oficiales (todas, también las de fuera del Distrito). En cada ventana cuenta solo las sedes",
          "que caen en ella, con las del contorno dentro. (a) Da n, el área y λ en las tres ventanas. (b) Un informe",
          sprintf("dice «en Bogotá hay %s colegios oficiales por kilómetro cuadrado».", f1(v1$urbana$lambda_km2)),
          "¿Qué ventana sostiene la cifra, y qué cuenta? Reescríbela para que sea verdadera. (c) La envolvente convexa no deja",
          "fuera ninguna sede. ¿Por qué eso no la hace la ventana neutral? Compara su área con la del Distrito y",
          "mide cuánta queda fuera de él."),
    "Antes de dividir, cuenta cuántas sedes quedan en cada recinto: el numerador también cambia. El contorno de la envolvente lo ponen los puntos.",
    list(fila("(a) Sedes en el perímetro urbano", v1$urbana$n),
         fila("(a) Sedes en el Distrito Capital", v1$distrito$n),
         fila("(a) Sedes en la envolvente", v1$convexa$n),
         fila("(a) Área del perímetro urbano (km²)", v1$urbana$area_km2),
         fila("(a) Área del Distrito (km²)", v1$distrito$area_km2),
         fila("(a) Área de la envolvente (km²)", v1$convexa$area_km2),
         fila("(a) λ urbana (sedes por km²)", v1$urbana$lambda_km2),
         fila("(a) λ del Distrito", v1$distrito$lambda_km2),
         fila("(a) λ de la envolvente", v1$convexa$lambda_km2),
         fila("(b) Ventana que sostiene la frase", "perímetro urbano"),
         fila("(b) Establecimientos (`dane_est`) distintos en el perímetro urbano", est1),
         fila("(b) Establecimientos por km² en el perímetro urbano", r10(lam_est1)),
         fila("(c) Área de la envolvente entre la del Distrito", razon),
         fila("(c) Área de la envolvente fuera del Distrito (km²)", fuera_dc_km2)),
    list(urbana = v1$urbana, distrito = v1$distrito, convexa = v1$convexa, razon_area = razon,
         fuera_dc_km2 = fuera_dc_km2, establecimientos = est1, lambda_est_km2 = r10(lam_est1)),
    paste(sprintf(paste("La cifra solo vale con el perímetro urbano y contando sedes, y la frase tiene que decir las dos",
                        "cosas: %s sedes oficiales por km² de suelo urbano, contando las %s que caen dentro."),
                  f1(v1$urbana$lambda_km2), mil(v1$urbana$n)),
          sprintf(paste("«Colegios» es otra cosa: esas %s sedes son de %s establecimientos (`dane_est`), que darían %s",
                        "por km²."), mil(v1$urbana$n), mil(est1), f2(lam_est1)),
          sprintf(paste("Con el Distrito la cifra es %s, unas cuatro veces menor, sin que haya cambiado ninguna",
                        "sede."), f2(v1$distrito$lambda_km2)),
          sprintf(paste("La envolvente parece no decidir nada porque las contiene todas, pero su contorno lo fijan las",
                        "sedes más extremas: abarca más área que el propio Distrito, y %s km² de ella caen fuera de",
                        "él. Una ventana dice dónde se buscó, y eso no sale de los puntos."), mil(fuera_dc_km2))))

  # -------------------------------------------------------------------
  # E2 · módulo 2 · una sola λ
  # -------------------------------------------------------------------
  message("  E2 · una sola λ")
  en_u <- dentro_de(ofi, URB); en_d <- dentro_de(ofi, DC)
  Au <- area.owin(URB) / 1e6; Ad <- area.owin(DC) / 1e6
  n2 <- c(sum(en_u), sum(en_d) - sum(en_u), sum(en_d)); A2 <- c(Au, Ad - Au, Ad); lam2 <- n2 / A2
  esp2 <- n2[3] * A2[1:2] / Ad
  p2 <- ppp(ofi[en_u, 1], ofi[en_u, 2], window = URB)
  q2 <- quadrat.test(p2, nx = 2, ny = 2)
  O2 <- as.vector(q2$observed); X2e <- as.vector(q2$expected)
  ind2 <- var(O2) / mean(O2); ref2 <- 1 + var(X2e) / mean(X2e)
  si(length(O2) == 4 && min(X2e) >= 5, "E2: la rejilla 2×2 ya no tiene cuatro celdas con esperanza de 5 o más")
  si(ind2 > ref2 && ref2 > 1 && q2$p.value < 0.05, "E2: la lectura dice que dentro del perímetro una λ no basta")
  si(abs(sum(lam2[1:2] * A2[1:2]) / Ad - lam2[3]) < 1e-9, "E2: la λ del Distrito ya no es el promedio ponderado")
  E$e2 <- uno("¿Una sola λ para las sedes oficiales?", 2,
    paste("Con las sedes oficiales: (a) calcula λ (sedes por km²) en el perímetro urbano, en el resto del Distrito",
          "(las sedes del D.C. que no están dentro del perímetro, sobre la diferencia de las dos áreas) y en el",
          "Distrito entero. (b) Si λ fuera la misma en todo el Distrito, ¿cuántas sedes esperarías en cada una de las",
          "dos partes? (c) Dentro del perímetro, parte en una rejilla 2×2 el rectángulo que lo encierra, cada celda",
          "recortada con el perímetro; una sede sobre una línea va a la celda de la izquierda o de abajo. Calcula el",
          "índice de dispersión de los cuatro conteos (varianza con divisor m − 1, entre la media), su referencia",
          "1 + S²(E)/Ē y el χ² del test de cuadrantes, con p a dos colas. ¿Basta una λ para describir el perímetro?"),
    "El índice de dispersión no se compara con 1 cuando las celdas tienen áreas distintas. La λ del Distrito es un promedio de las otras dos, con las áreas como pesos.",
    list(fila("(a) λ urbana (sedes por km²)", r10(lam2[1])), fila("(a) λ del resto del Distrito", r10(lam2[2])),
         fila("(a) λ del Distrito entero", r10(lam2[3])), fila("(a) λ urbana entre la del resto", r10(lam2[1] / lam2[2])),
         fila("(b) Esperadas en el perímetro con una sola λ", r10(esp2[1])),
         fila("(b) Observadas en el perímetro", as.integer(n2[1])),
         fila("(b) Esperadas en el resto", r10(esp2[2])), fila("(b) Observadas en el resto", as.integer(n2[2])),
         fila("(c) Observadas por celda (arriba izq. · arriba der. · abajo izq. · abajo der.)", junta(O2)),
         fila("(c) Esperadas por celda", junta(f1(X2e))),
         fila("(c) Índice de dispersión", r10(ind2)), fila("(c) Referencia 1 + S²(E)/Ē", r10(ref2)),
         fila("(c) χ² (3 grados de libertad)", r10(q2$statistic)),
         fila("(c) p del χ² (dos colas)", sprintf("%.1e", q2$p.value))),
    list(n = I(as.integer(n2)), area_km2 = I(r10(A2)), lambda_km2 = I(r10(lam2)), esperadas = I(r10(esp2)),
         observadas_celda = I(as.integer(O2)), esperadas_celda = I(r10(X2e)), indice = r10(ind2),
         referencia = r10(ref2), chi2 = r10(q2$statistic), p_valor = signif(q2$p.value, 6)),
    paste(sprintf(paste("No hay una λ que describa el Distrito: la urbana es %s veces la del resto, y el promedio (%s)",
                        "no es la intensidad de ninguna de las dos partes."), f1(lam2[1] / lam2[2]), f2(lam2[3])),
          "La λ de cada recinto es un promedio sobre él, y por eso se publica por partes, diciendo de qué recinto es cada una.",
          sprintf(paste("Dentro del perímetro las celdas van de %d a %d sedes, con esperadas de %s a %s: el índice (%s)",
                        "supera a su referencia (%s) y el χ² rechaza el Poisson homogéneo."),
                  min(O2), max(O2), f1(min(X2e)), f1(max(X2e)), f2(ind2), f2(ref2)),
          "No basta, pues, con un Poisson de una sola λ, y el rechazo no dice más: puede que λ cambie de un lugar a otro (capítulo 5) o que las sedes se agrupen con λ constante, o las dos cosas; los conteos no dicen cuál."))

  # -------------------------------------------------------------------
  # E3 · módulos 3 y 4 · dos cocientes cercanos a 1
  # -------------------------------------------------------------------
  message("  E3 · dos cocientes cercanos a 1")
  g3 <- list(estrato = sedes$estrato_txt == "No indica estrato", tecnico = sedes$caracter == "Tecnico")
  lado <- sqrt(area.owin(URB))
  s3 <- lapply(g3, function(sel) {
    xy <- XY[which(sel), ]; xy <- xy[dentro_de(xy, URB), ]
    p <- ppp(xy[, 1], xy[, 2], window = URB); n <- npoints(p); obs <- R_ing(p, URB)
    set.seed(SEMILLA)
    sim <- replicate(999, R_ing(runifpoint(n, URB), URB))
    set.seed(SEMILLA)
    sinb <- replicate(999, {
      q <- runifpoint(n, square(lado)); d <- pairdist(q, periodic = TRUE); diag(d) <- Inf
      mean(apply(d, 1, min)) * 2 * sqrt(n / lado^2)
    })
    list(n = n, R = r10(obs), banda = I(r10(quantile(sim, c(0.025, 0.5, 0.975)))),
         menores = as.integer(sum(sim <= obs)), sin_borde = r10(median(sinb)))
  })
  a3 <- s3$estrato; b3 <- s3$tecnico
  si(a3$R > 1 && a3$R > a3$banda[1] && a3$R < a3$banda[2], "E3: «No indica estrato» ya no está dentro de la banda, bajo su centro")
  si(b3$R < 1 && b3$R < b3$banda[1], "E3: las técnicas ya no quedan por debajo de la banda")
  si(min(a3$banda[2], b3$banda[2]) > 1.05 && all(abs(c(a3$sin_borde, b3$sin_borde) - 1) < 0.01),
     "E3: la lectura dice que la mediana es mayor que 1 por el borde")
  si(f2(a3$banda[2]) == f2(b3$banda[2]) && f2(a3$sin_borde) == f2(b3$sin_borde),
     "E3: la lectura da una sola mediana para los dos grupos")
  veredicto <- function(s) if (s$R < s$banda[1]) "por debajo de la banda" else if (s$R > s$banda[3])
    "por encima de la banda" else "dentro de la banda"
  E$e3 <- uno("Dos cocientes cercanos a 1", c(3, 4),
    paste("Toma dos grupos de sedes dentro del perímetro urbano: las de `estrato_txt == \"No indica estrato\"` y las",
          "de `caracter == \"Tecnico\"` (sin tilde en el archivo). (a) Calcula la R de Clark-Evans de cada grupo sin",
          "corregir el borde: distancia media al vecino más próximo del mismo grupo, por 2·√(n/|W|). ¿Qué dirías",
          "mirando solo si es mayor o menor que 1? (b) Simula 999 patrones de CSR con el mismo n en el mismo",
          "perímetro (semilla 2026) y da los cuantiles 2.5 %, 50 % y 97.5 % de su R. (c) Declara para cada grupo si",
          "su R queda fuera de la banda y explica por qué la banda no está centrada en 1: repite la simulación con el",
          "mismo n en un cuadrado de igual área sin borde (sus lados opuestos se tocan). ¿Qué no permite afirmar",
          "ninguno de los dos veredictos?"),
    "Compara cada R con las R del azar hechas en la misma ventana y con el mismo n, no con 1. Un punto pegado al borde busca su vecino solo dentro.",
    list(fila("(a) Sedes «No indica estrato»", a3$n), fila("(a) R «No indica estrato»", a3$R),
         fila("(a) Sedes técnicas", b3$n), fila("(a) R de las técnicas", b3$R),
         fila("(b) CSR «No indica estrato» (2.5 % · 50 % · 97.5 %)", junta(f3(a3$banda))),
         fila("(b) CSR técnicas (2.5 % · 50 % · 97.5 %)", junta(f3(b3$banda))),
         fila("(b) Simulaciones de 999 con R ≤ la observada: «No indica estrato»", a3$menores),
         fila("(b) Simulaciones de 999 con R ≤ la observada: técnicas", b3$menores),
         fila("(c) Veredicto «No indica estrato»", veredicto(a3)), fila("(c) Veredicto técnicas", veredicto(b3)),
         fila("(c) Mediana de R sin borde (n del primero)", a3$sin_borde),
         fila("(c) Mediana de R sin borde (n de las técnicas)", b3$sin_borde)),
    list(estrato = a3, tecnico = b3, nsim = 999L),
    paste(sprintf(paste("Las dos R están cerca de 1 y la comparación con 1 falla en las dos direcciones: %s parecería",
                        "tirar a regular y está dentro de la banda, por debajo de su centro; %s parecería «casi",
                        "aleatorio» y está por debajo de lo que produce el azar (%d de las 999 simulaciones llegan tan",
                        "abajo)."), f2(a3$R), f2(b3$R), b3$menores),
          sprintf(paste("La mediana del azar es %s y no 1 por el borde: con el mismo n en un cuadrado de igual área",
                        "sin borde, la mediana queda en %s."), f2(a3$banda[2]), f2(a3$sin_borde)),
          "«Dentro de la banda» no prueba CSR, y «por debajo» no dice si las sedes técnicas se atraen o si λ cambia de una zona a otra."))

  # -------------------------------------------------------------------
  # E4 · módulo 5 · el mismo χ², otro patrón
  # -------------------------------------------------------------------
  message("  E4 · el mismo χ², otro patrón")
  d4 <- patron("japanesepines")
  centro <- function(v) (pmin(floor(3 * v), 2) + 0.5) / 3
  pa <- ppp(d4$x, d4$y, window = square(1))
  pb <- ppp(centro(d4$x) + 0.5 * (d4$x - centro(d4$x)), centro(d4$y) + 0.5 * (d4$y - centro(d4$y)), window = square(1))
  s4 <- lapply(list(original = pa, contraido = pb), function(p) {
    q <- quadrat.test(p, nx = 3, ny = 3); dm <- mean(nndist(p))
    list(conteos = I(as.integer(q$observed)), esperado = r10(q$expected[1]), chi2 = r10(q$statistic),
         p_valor = r10(q$p.value), dist = r10(dm), R = r10(R_ing(p)))
  })
  si(identical(s4$original$conteos, s4$contraido$conteos), "E4: los conteos ya no coinciden")
  si(s4$original$p_valor > 0.05 && s4$original$esperado >= 5, "E4: el test ya no «no rechaza» con el supuesto cumplido")
  si(s4$contraido$R < 0.7 && s4$original$R > 1 && s4$original$R < 1.1, "E4: las R ya no separan los dos patrones")
  xy4 <- c(d4$x, d4$y)
  si(!any(abs(3 * xy4 - round(3 * xy4)) < 1e-9 & xy4 > 0 & xy4 < 1), "E4: hay un pino sobre una línea de la rejilla")
  si(s4$contraido$dist < 0.6 * s4$original$dist, "E4: la distancia media ya no cae casi a la mitad")
  set.seed(SEMILLA)
  sim4 <- replicate(999, R_ing(runifpoint(npoints(pa), square(1))))
  banda4 <- unname(quantile(sim4, c(0.025, 0.975)))
  si(s4$contraido$R < banda4[1] && s4$original$R > banda4[1] && s4$original$R < banda4[2],
     "E4: la banda del azar ya no separa los dos patrones")
  E$e4 <- uno("El mismo χ², otro patrón", 5,
    paste("Con los pinos japoneses (`cap4_regimenes.csv`, `patron == \"japanesepines\"`, ventana [0, 1]×[0, 1]) y la",
          "rejilla 3×3 de celdas iguales, construye un segundo patrón sin sortear nada: acerca cada pino al centro de",
          "su celda hasta la mitad de la distancia, p′ = c + 0.5·(p − c). (a) Comprueba los conteos por celda y el",
          "número esperado, y calcula el χ² y su p (dos colas) para los dos. (b) Calcula para los dos la distancia",
          "media al vecino más próximo y la R de Clark-Evans sin corregir. (c) Un informe dice «el test de cuadrantes",
          "no rechaza, así que el segundo patrón es compatible con el azar».",
          sprintf(paste("En 999 patrones de CSR con el mismo n en el mismo cuadrado (semilla 2026), la R sin corregir queda",
                        "entre %s y %s (cuantiles 2.5 %% y 97.5 %%)."), f2(banda4[1]), f2(banda4[2])),
          "Lee contra esa banda la R del segundo patrón: ¿qué pondrías al lado del χ² para que no se pueda leer así?"),
    "El χ² solo lee cuántos puntos hay en cada celda. Dibuja los dos patrones con la rejilla encima antes de contestar (c).",
    list(fila("(a) Conteos por celda, de menor a mayor (iguales en los dos)", junta(sort(s4$original$conteos))),
         fila("(a) Esperados por celda", s4$original$esperado),
         fila("(a) χ² de los dos", s4$original$chi2), fila("(a) p del χ² (dos colas)", s4$original$p_valor),
         fila("(b) Distancia media al vecino, original", s4$original$dist),
         fila("(b) Distancia media al vecino, contraído", s4$contraido$dist),
         fila("(b) R, original", s4$original$R), fila("(b) R, contraído", s4$contraido$R),
         fila("(c) R del azar con el mismo n (2.5 % · 97.5 %)", junta(f3(banda4))),
         fila("(c) Lo que se reporta al lado", "una medida de distancias, contra su referencia")),
    list(original = s4$original, contraido = s4$contraido, banda = I(r10(banda4))),
    paste(sprintf(paste("El χ² es idéntico (%s) porque los conteos lo son, y en ninguno rechaza (p = %s). La distancia",
                        "media al vecino cae casi a la mitad, de %s a %s, y la R pasa de %s a %s: el segundo patrón son",
                        "nueve grumos, puestos ahí a propósito."), f2(s4$original$chi2), f3(s4$original$p_valor),
                  f3(s4$original$dist), f3(s4$contraido$dist), f2(s4$original$R), f2(s4$contraido$R)),
          sprintf(paste("El test no está mal: contesta otra pregunta. Al lado hay que poner algo que mida distancias, leído",
                        "contra su referencia: la R de %s queda por debajo de la banda del azar (%s a %s), y una R sin su",
                        "referencia tampoco decide (módulo 4)."), f2(s4$contraido$R), f2(banda4[1]), f2(banda4[2]))))

  # -------------------------------------------------------------------
  # E5 · módulo 6 · la rejilla que decide
  # -------------------------------------------------------------------
  message("  E5 · la rejilla que decide")
  t5 <- XY[which(sedes$caracter == "Tecnico"), ]; t5 <- t5[dentro_de(t5, URB), ]
  p5 <- ppp(t5[, 1], t5[, 2], window = URB)
  ks5 <- 2:6
  b5 <- lapply(ks5, function(k) {
    q <- suppressWarnings(quadrat.test(p5, nx = k, ny = k))
    set.seed(SEMILLA)
    mc <- suppressWarnings(quadrat.test(p5, nx = k, ny = k, method = "MonteCarlo", nsim = 9999, verbose = FALSE))
    list(celdas = length(q$observed), emin = r10(min(q$expected)), chi2 = r10(q$statistic),
         p = signif(q$p.value, 6), p_mc = signif(mc$p.value, 6))
  })
  col5 <- function(c) sapply(b5, `[[`, c)
  cumple <- col5("emin") >= 5
  cambia <- ks5[(col5("p") < 0.05) != (col5("p_mc") < 0.05)]
  rot <- function(k) paste0(k, "×", k)
  si(identical(ks5[cumple], 2L), "E5: la única rejilla con todas las esperanzas de 5 o más ya no es la 2×2")
  si(col5("p")[1] < 0.05 && col5("p_mc")[1] < 0.05, "E5: la 2×2 ya no rechaza con las dos cuentas")
  si(identical(cambia, c(4L, 6L)) && all(col5("p_mc")[c(3, 5)] > 0.05), "E5: el veredicto ya no cambia en la 4×4 y la 6×6")
  si(all(col5("p")[c(2, 4)] < 0.05 & col5("p_mc")[c(2, 4)] < 0.05), "E5: la 3×3 y la 5×5 ya no rechazan con las dos")
  E$e5 <- uno("La rejilla que decide", 6,
    paste("Con las sedes técnicas (`caracter == \"Tecnico\"`) dentro del perímetro urbano, aplica el test de",
          "cuadrantes (p a dos colas) con las rejillas 2×2, 3×3, 4×4, 5×5 y 6×6 sobre el rectángulo que encierra el",
          "perímetro, cada celda recortada; solo cuentan las celdas con área dentro, y una sede sobre una línea va a",
          "la celda de la izquierda o de abajo. (a) Para cada rejilla da el número de celdas, la esperanza mínima, el",
          "χ² y su p. ¿Cuáles cumplen que ninguna celda espere menos de 5? (b) Repite cada p por Monte Carlo con 9999",
          "simulaciones y semilla 2026. ¿En qué rejillas cambia el veredicto al 5 %? (c) Escribe la línea del",
          "informe: qué rejilla, qué p y qué dices de las otras."),
    "Mira la columna de la esperanza mínima antes que la del p. El Monte Carlo no usa la aproximación χ².",
    list(fila("(a) Sedes técnicas en el perímetro", npoints(p5)),
         fila("(a) Celdas, de 2×2 a 6×6", junta(col5("celdas"))),
         fila("(a) Esperanza mínima", junta(f2(col5("emin")))),
         fila("(a) χ²", junta(f2(col5("chi2")))),
         fila("(a) p de la aproximación χ²", junta(f4(col5("p")))),
         fila("(b) p por Monte Carlo", junta(f4(col5("p_mc")))),
         fila("(b) Rejillas en que cambia el veredicto", paste(rot(cambia), collapse = " y ")),
         fila("(c) Rejilla que se publica", "2×2, con su esperanza mínima")),
    list(n = npoints(p5), ks = I(ks5), celdas = I(col5("celdas")), emin = I(col5("emin")), chi2 = I(col5("chi2")),
         p = I(col5("p")), p_mc = I(col5("p_mc")), nsim = 9999L),
    paste(sprintf(paste("Solo la 2×2 cumple la regla (su celda menor espera %s), y rechaza con las dos cuentas",
                        "(%s, y %s por Monte Carlo)."), f2(col5("emin")[1]), f4(col5("p")[1]), f4(col5("p_mc")[1])),
          "En las demás la regla se incumple, y eso no es inocuo: en la 4×4 y la 6×6 la aproximación rechaza y la simulación no.",
          "Se publica la 2×2, con su esperanza mínima, y se dice que con rejillas más finas el veredicto depende del tamaño de celda. La rejilla no se elige por su p."))

  # -------------------------------------------------------------------
  # E6 · módulo 7 · G y F en los pinos suecos
  # -------------------------------------------------------------------
  message("  E6 · G y F en los pinos suecos")
  d6 <- patron("swedishpines")
  W6 <- owin(c(0, 96), c(0, 100))
  p6 <- ppp(d6$x, d6$y, window = W6)
  sitios <- expand.grid(x = seq(0.5, 95.5, 1), y = seq(0.5, 99.5, 1))
  al_punto <- nncross(ppp(sitios$x, sitios$y, window = W6), p6, what = "dist")
  al_vecino <- nndist(p6)
  borde_p <- bdist.points(p6)
  borde_s <- pmin(sitios$x, 96 - sitios$x, sitios$y, 100 - sitios$y)
  lam6 <- npoints(p6) / area.owin(W6)
  r6 <- seq(0, 12, 0.25)
  G <- sapply(r6, function(u) mean(al_vecino[borde_p > u] <= u))
  Fr <- sapply(r6, function(u) mean(al_punto[borde_s > u] <= u))
  csr6 <- 1 - exp(-lam6 * pi * r6^2)
  J <- (1 - G) / (1 - Fr)
  en <- match(c(2, 4, 6, 8), r6)
  # tres rejillas de sitios: la del enunciado y dos más, para ver qué signo de F − CSR aguanta el cambio
  rejillas <- list(sitios, expand.grid(x = seq(0.25, 95.75, 0.5), y = seq(0.25, 99.75, 0.5)),
                   expand.grid(x = 0:96, y = 0:100))
  reja <- lapply(rejillas, function(s) {
    d <- nncross(ppp(s$x, s$y, window = W6), p6, what = "dist")
    b <- pmin(s$x, 96 - s$x, s$y, 100 - s$y)
    F26 <- sapply(c(2, 6), function(u) mean(d[b > u] <= u))
    G2 <- mean(al_vecino[borde_p > 2] <= 2)
    list(n = nrow(s), dif = F26 - csr6[match(c(2, 6), r6)], J2 = (1 - G2) / (1 - F26[1]))
  })
  n_reja <- sapply(reja, `[[`, "n")
  dif2 <- sapply(reja, function(z) z$dif[1]); dif6 <- sapply(reja, function(z) z$dif[2])
  dmin <- min(al_vecino); med_g <- median(al_vecino); med_f <- median(al_punto)
  med_c <- sqrt(log(2) / (pi * lam6))
  si(all(G[-1] <= csr6[-1]) && G[en[1]] == 0, "E6: G ya no queda bajo la CSR en todo el tramo")
  si(dif2[1] < 0 && all(dif2[2:3] > 0), "E6: el signo de F − CSR en r = 2 ya no cambia con la rejilla")
  si(all(dif6 > 0.1), "E6: F ya no queda claramente sobre la CSR en r = 6 con las tres rejillas")
  si(all(sapply(reja, `[[`, "J2") > 1), "E6: J en r = 2 ya no es mayor que 1 con las tres rejillas")
  si(all(J[r6 > 0 & Fr <= 0.9] >= 1), "E6: J ya no es 1 o más mientras F no pasa de 0.9")
  si(med_f < med_c && med_c < med_g, "E6: las medianas ya no apuntan las dos a regularidad")
  men <- function(x) gsub("-", "\u2212", x, fixed = TRUE)
  E$e6 <- uno("G y F en los pinos suecos", 7,
    paste("Toma los pinos suecos (`patron == \"swedishpines\"`), ventana [0, 96]×[0, 100] decímetros. Calcula G con las",
          "distancias de cada pino a su vecino y F con las de 9600 sitios (los centros de celdas de 1 dm: x = 0.5, …,",
          "95.5; y = 0.5, …, 99.5) al pino más próximo, las dos por muestra reducida: en cada r solo cuentan los",
          "pinos, o sitios, a más de r del borde. No uses `Fest()`, `Jest()` ni `distmap()` de un `ppp`. (a) Dibuja",
          "G, F y 1 − exp(−λπr²) para r de 0 a 12 dm (paso 0.25) y da sus valores en r = 2, 4, 6 y 8. (b) Di desde",
          "dónde mide cada curva y a qué régimen apunta. (c) Calcula J = (1 − G)/(1 − F) en r = 2, 4 y 6, y compara las",
          "medianas de las distancias de G y de F con la de la CSR, √(ln 2/(πλ)). Repite F con dos rejillas de sitios",
          "más, los centros de celdas de 0.5 dm (desde 0.25) y los nodos cada 1 dm (desde 0, con el contorno), cuenta",
          "cuántos sitios tiene cada una y da F − CSR en r = 2 y en r = 6 con las tres. ¿Por qué no basta mirar r = 2?"),
    "Cada curva se compara con la de la CSR sobre un tramo y no en un punto. Antes de leer un signo, pregúntate de dónde salen los sitios de F.",
    list(fila("(a) G en r = 2, 4, 6, 8 dm", junta(f4(G[en]))), fila("(a) F en r = 2, 4, 6, 8 dm", junta(f4(Fr[en]))),
         fila("(a) CSR en r = 2, 4, 6, 8 dm", junta(f4(csr6[en]))),
         fila("(b) Régimen al que apuntan", "regular: G por debajo y F por encima"),
         fila("(b) Distancia mínima entre dos pinos (dm)", r10(dmin)),
         fila("(c) J en r = 2, 4, 6 dm", junta(f2(J[en[1:3]]))),
         fila("(c) Mediana de la distancia al vecino, G (dm)", r10(med_g)),
         fila("(c) Mediana de la distancia de sitio a pino, F (dm)", r10(med_f)),
         fila("(c) Mediana de la CSR (dm)", r10(med_c)),
         fila("(c) Sitios: centros de 1 dm · centros de 0.5 dm · nodos", junta(n_reja)),
         fila("(c) F − CSR en r = 2 dm, con las tres rejillas", junta(men(f4(dif2)))),
         fila("(c) F − CSR en r = 6 dm, con las tres rejillas", junta(men(f4(dif6))))),
    list(r = I(c(2, 4, 6, 8)), G = I(r10(G[en])), F = I(r10(Fr[en])), csr = I(r10(csr6[en])), J = I(r10(J[en[1:3]])),
         dmin = r10(dmin), mediana_G = r10(med_g), mediana_F = r10(med_f), mediana_csr = r10(med_c),
         n_sitios = nrow(sitios), rejillas_n = I(as.integer(n_reja)), dif_r2 = I(r10(dif2)), dif_r6 = I(r10(dif6))),
    paste(sprintf(paste("G mide desde los pinos y queda bajo la CSR en todo el tramo: no hay ningún vecino a menos de",
                        "%s dm, y la mitad de los pinos solo lo encuentra a unos %s dm, cuando al azar serían %s."),
                  f1(dmin), f1(med_g), f1(med_c)),
          sprintf(paste("F mide desde sitios que no son pinos, y la mitad de ellos llega a un pino en %s dm, antes que al",
                        "azar: quedan menos huecos grandes. Las dos apuntan a regularidad, y J es mayor que 1."), f1(med_f)),
          sprintf(paste("En r = 2 dm F − CSR vale %s con los centros de 1 dm, y %s y %s con las otras dos rejillas: el",
                        "signo lo pone la rejilla de sitios. En r = 6 dm va de %s a %s",
                        "y no cambia de signo."), men(f4(dif2[1])), f4(dif2[2]), f4(dif2[3]), f3(min(dif6)), f3(max(dif6))),
          "J en r = 2 es mayor que 1 con las tres porque ahí G vale 0: eso lo aporta G, no F.",
          "Si la separación es más que azar lo decide un test global hecho con la propia función (módulo 11); el del ejercicio 11 es de L, no de G ni de F."))

  # -------------------------------------------------------------------
  # E7 · módulo 7 · dos sedes en la misma coordenada
  # -------------------------------------------------------------------
  message("  E7 · dos sedes en la misma coordenada")
  s7 <- sedes[sedes$sector == "No oficial", ]
  xy7 <- st_coordinates(s7); k7 <- dentro_de(xy7, URB); s7 <- s7[k7, ]; xy7 <- xy7[k7, ]
  p7 <- ppp(xy7[, 1], xy7[, 2], window = URB)
  d7 <- nndist(p7)
  clave <- paste(xy7[, 1], xy7[, 2]); rep7 <- clave %in% clave[duplicated(clave)]
  sitios7 <- length(unique(clave[rep7]))
  distintos <- sum(tapply(s7$dane_est[rep7], clave[rep7], function(v) length(unique(v)) > 1))
  u7 <- unique(p7)
  G0 <- mean(d7 == 0)
  R7 <- R_ing(p7, URB); R7u <- R_ing(u7, URB); m7a <- median(d7); m7u <- median(nndist(u7))
  l7 <- npoints(p7) / area.owin(URB) * 1e6; l7u <- npoints(u7) / area.owin(URB) * 1e6
  si(distintos == sitios7, "E7: ya hay un sitio con sedes del mismo establecimiento")
  si(R7u > R7 && m7u > m7a, "E7: al colapsar ya no suben R y la mediana")
  E$e7 <- uno("Dos sedes en la misma coordenada", 7,
    paste("Toma las sedes con `sector == \"No oficial\"` dentro del perímetro urbano. (a) ¿Cuántas comparten",
          "coordenada exacta con otra del mismo grupo, en cuántos sitios, y cuánto vale la G sin corregir en r = 0?",
          "(b) Mira `dane_est` en esos sitios: ¿son el mismo establecimiento o distintos? (c) Calcula la R de",
          "Clark-Evans sin corregir y la mediana de la distancia al vecino con todas las sedes y dejando una por",
          "coordenada. Calcula también las sedes por km² contando sedes y contando sitios. Decide: para estudiar a qué",
          "distancia de una sede privada hay otra, ¿colapsas, ponderas o conservas? ¿Y si la pregunta fuera sobre",
          "edificios?"),
    "Dos filas en la misma coordenada son vecinas a distancia cero. Antes de borrar una, averigua qué es cada una.",
    list(fila("(a) Sedes no oficiales en el perímetro", npoints(p7)),
         fila("(a) Sedes que comparten coordenada", as.integer(sum(rep7))),
         fila("(a) Sitios compartidos", as.integer(sitios7)),
         fila("(a) G sin corregir en r = 0", r10(G0)),
         fila("(b) Sitios con establecimientos distintos", as.integer(distintos)),
         fila("(c) R con todas las sedes", r10(R7)), fila("(c) R con una por coordenada", r10(R7u)),
         fila("(c) Mediana del vecino con todas (m)", r10(m7a)),
         fila("(c) Mediana del vecino con una por coordenada (m)", r10(m7u)),
         fila("(c) Puntos con una por coordenada", npoints(u7)),
         fila("(c) Sedes por km², contando sedes (o ponderando cada sitio)", r10(l7)),
         fila("(c) Sedes por km², contando sitios", r10(l7u))),
    list(n = npoints(p7), compartidas = as.integer(sum(rep7)), sitios = as.integer(sitios7), G0 = r10(G0),
         distintos = as.integer(distintos), R = r10(R7), R_unicas = r10(R7u), mediana = r10(m7a),
         mediana_unicas = r10(m7u), n_unicas = npoints(u7), lambda = r10(l7), lambda_sitios = r10(l7u)),
    paste(sprintf(paste("Las %d sedes que comparten coordenada son de establecimientos distintos en los %d sitios: no",
                        "son registros repetidos."), sum(rep7), sitios7),
          sprintf(paste("Para la pregunta sobre sedes se conservan y se declara el %s %% a distancia cero; colapsar",
                        "quitaría sedes que existen y subiría la mediana de %s a %s m."), f1(100 * G0),
                  mil(m7a), mil(m7u)),
          sprintf(paste("Ponderar (un punto por sitio con peso igual a su número de sedes) conserva la cuenta, %s sedes",
                        "por km² y no %s. Las distancias se miden entre sitios: si se ignoran los pesos, la mediana y la R",
                        "son las de «una por coordenada». Ponderar sirve aquí para contar (λ, cuadrantes); una distancia",
                        "ponderada sería otra cifra, que no se calcula."), f2(l7), f2(l7u)),
          "Si la pregunta es por edificios o locales, se cuenta una vez por coordenada, pero el archivo no dice si una coordenada compartida es un mismo edificio o una ubicación aproximada, y eso también se declara."))

  # -------------------------------------------------------------------
  # E8 · módulo 8 · K a mano con seis puntos
  # -------------------------------------------------------------------
  message("  E8 · K a mano con seis puntos")
  a8 <- 10; b8 <- 6
  curva <- function(x, y, r) {
    n <- length(x)
    dx <- abs(outer(x, x, "-")); dy <- abs(outer(y, y, "-")); d <- round(sqrt(dx^2 + dy^2), 9)
    w <- a8 * b8 / ((a8 - dx) * (b8 - dy)); s <- row(d) != col(d) & d <= r
    list(parejas = sum(s), suma = sum(w[s]), K = a8 * b8 / (n * (n - 1)) * sum(w[s]), d = d[row(d) != col(d)])
  }
  x8 <- c(2, 2.3, 7, 7.4, 5, 1); y8 <- c(2, 2.4, 4, 4.3, 1, 5)
  x8b <- x8; y8b <- y8; x8b[2] <- 3.5; y8b[2] <- 3
  LmR <- function(K, r) sqrt(K / pi) - r
  c06 <- curva(x8, y8, 0.6); c15 <- curva(x8, y8, 1.5); m06 <- curva(x8b, y8b, 0.6); m15 <- curva(x8b, y8b, 1.5)
  entre <- sum(c06$d > 0.6 & c06$d <= 1.5)
  rr <- round(seq(0.05, 1.5, 0.01), 2)
  Lr <- sapply(rr, function(u) LmR(curva(x8, y8, u)$K, u))
  imax <- which.max(Lr); r_max <- rr[imax]
  set.seed(SEMILLA)
  r2 <- seq(0.51, 1.5, 0.01)
  res <- replicate(9999, {
    u <- runif(6, 0, a8); v <- runif(6, 0, b8)
    dx <- abs(outer(u, u, "-")); dy <- abs(outer(v, v, "-")); d <- sqrt(dx^2 + dy^2)
    w <- a8 * b8 / ((a8 - dx) * (b8 - dy)); diag(d) <- Inf
    K <- a8 * b8 / 30 * cumsum(c(0, w[order(d)]))[findInterval(c(0.6, 1.5, r2), sort(d)) + 1]
    c(K[1] >= c06$K, K[2] >= c15$K, all(K[-(1:2)] > pi * r2^2))
  })
  azar <- rowMeans(res)
  si(isTRUE(all.equal(c06$K, c15$K)) && entre == 0, "E8: la lectura y la tabla cuentan con que entre 0.6 y 1.5 no entra ninguna pareja")
  si(all(Lr[rr >= 0.51 - 1e-9] > 0) && all(diff(Lr[imax:length(Lr)]) < 0) && abs(r_max - 0.5) < 1e-9,
     "E8: L − r ya no hace su máximo en 0.50 y baja sin volver a cero")
  si(m06$K < 0.55 * c06$K && LmR(m15$K, 1.5) < 0, "E8: con B movido ya no se pierde la mitad de K ni cambia de signo L − r en 1.5")
  si(azar[1] < 0.02 && azar[2] > 0.3 && azar[2] < 0.5 && azar[3] > 0.05 && azar[3] < 0.12,
     "E8: las frecuencias bajo CSR se salen de lo que dice la lectura")
  E$e8 <- uno("K a mano con seis puntos", 8,
    paste("Seis puntos (metros) en la ventana [0, 10]×[0, 6]: A(2, 2), B(2.3, 2.4), C(7, 4), D(7.4, 4.3), E(5, 1) y",
          "F(1, 5). Usa \\(\\hat K(r) = \\frac{|W|}{n(n-1)} \\sum w_{ij}\\,\\mathbf{1}\\{d_{ij} \\le r\\}\\) sobre parejas",
          "ordenadas, con el peso de traslación \\(w_{ij} = \\frac{ab}{(a-|\\Delta x|)(b-|\\Delta y|)}\\). (a) Calcula K̂ y L − r en r = 0.6 m y r = 1.5 m, anotando las parejas que",
          "entran, y dibuja L − r de 0.05 a 1.5 m (paso 0.01). ¿Cuántas parejas tienen distancia entre 0.6 y 1.5 m?",
          "(b) Mueve solo B a (3.5, 3) y repite. ¿Cuánto de K̂ ponía esa pareja? (c) Con los seis puntos originales,",
          "L − r está sobre cero en todo el tramo de 0.51 a 1.5 m, y alguien escribe «el patrón está agrupado».",
          "Simula 9999 patrones de CSR de 6 puntos en la misma ventana (semilla 2026): ¿con qué frecuencia K̂(0.6) y",
          "K̂(1.5) llegan a las observadas, y con qué frecuencia la curva queda sobre cero en todo [0.51, 1.5]?",
          "Decide si la frase se puede escribir y qué falta para decirlo."),
    "Cuenta cuántas parejas sostienen la curva. Una curva sola no trae con qué compararla.",
    list(fila("(a) Parejas ordenadas en r = 0.6 m", as.integer(c06$parejas)),
         fila("(a) Suma de sus pesos", r10(c06$suma)),
         fila("(a) K̂ en 0.6 m (m²)", r10(c06$K)), fila("(a) K̂ en 1.5 m (m²)", r10(c15$K)),
         fila("(a) π r² en 0.6 m", r10(pi * 0.6^2)), fila("(a) π r² en 1.5 m", r10(pi * 1.5^2)),
         fila("(a) L − r en 0.6 m", r10(LmR(c06$K, 0.6))), fila("(a) L − r en 1.5 m", r10(LmR(c15$K, 1.5))),
         fila("(a) Parejas con distancia entre 0.6 y 1.5 m", as.integer(entre)),
         fila("(a) Máximo de L − r (m)", r10(Lr[imax])), fila("(a) r del máximo (m)", f2(r_max)),
         fila("(b) Con B movido: parejas ordenadas en 0.6 m", as.integer(m06$parejas)),
         fila("(b) Con B movido: K̂ (m²)", r10(m06$K)),
         fila("(b) Con B movido: L − r en 0.6 m", r10(LmR(m06$K, 0.6))),
         fila("(b) Con B movido: L − r en 1.5 m", r10(LmR(m15$K, 1.5))),
         fila("(c) Azar con K̂(0.6) tan alta como la observada", r10(azar[1])),
         fila("(c) Azar con K̂(1.5) tan alta como la observada", r10(azar[2])),
         fila("(c) Azar con la curva sobre cero en todo [0.51, 1.5]", r10(azar[3])),
         fila("(c) ¿Se puede escribir «agrupado»?", "no, a partir de la curva sola")),
    list(parejas = as.integer(c06$parejas), suma = r10(c06$suma), K06 = r10(c06$K), K15 = r10(c15$K),
         L06 = r10(LmR(c06$K, 0.6)), L15 = r10(LmR(c15$K, 1.5)), entre = as.integer(entre), L_max = r10(Lr[imax]),
         r_max = r10(r_max), movido_parejas = as.integer(m06$parejas), movido_K = r10(m06$K),
         movido_L06 = r10(LmR(m06$K, 0.6)), movido_L15 = r10(LmR(m15$K, 1.5)), azar = I(r10(azar)), nsim = 9999L),
    paste(sprintf(paste("Toda la curva por encima de cero sale de dos parejas, A con B y C con D, a 0.5 m. Una sola de",
                        "ellas pone la mitad de K̂ (%s m² de %s), y sin ella L − r a 1.5 m cambia de signo."),
                  f2(c06$K - m06$K), f2(c06$K)),
          sprintf(paste("La frase no se puede escribir a partir de la curva: a 1.5 m el azar de seis puntos llega a esa",
                        "K̂ en %s de cada 10 patrones, y deja la curva sobre cero en todo el tramo en %s de cada 100. A",
                        "0.6 m solo llega en %s de cada 1000, pero ese r se eligió después de ver dónde estaban las",
                        "parejas."), round(10 * azar[2]), round(100 * azar[3]), round(1000 * azar[1])),
          "Faltaría fijar antes el tramo y el estadístico y contrastar contra el azar (módulo 11); y aun rechazando, «agrupado» no diría por qué.",
          "Lo que sí se escribe: hay dos parejas a 0.5 m. No se mira más allá de 1.5 m, un cuarto del lado corto (el límite por defecto de `Kest()`), porque los pesos crecen."))

  # -------------------------------------------------------------------
  # E9 · módulo 9 · qué se puede escribir a corta distancia
  # -------------------------------------------------------------------
  message("  E9 · g a corta distancia")
  d9 <- patron("swedishpines"); n9 <- nrow(d9)
  i <- rep(1:n9, n9); j <- rep(1:n9, each = n9); dis <- i != j
  dx <- abs(d9$x[i] - d9$x[j])[dis]; dy <- abs(d9$y[i] - d9$y[j])[dis]
  rd <- sqrt(dx^2 + dy^2); wd <- 96 * 100 / ((96 - dx) * (100 - dy))
  g_anillos <- function(cortes) {
    s <- cut(rd, cortes, right = TRUE); suma <- tapply(wd, s, sum); suma[is.na(suma)] <- 0
    as.vector(96 * 100 / (n9 * (n9 - 1)) * suma / (pi * diff(cortes^2)))
  }
  g2 <- g_anillos(seq(0, 24, 2))
  anchos <- lapply(c(1, 2, 3), function(w) { cortes <- seq(0, 24, w); list(hi = cortes[-1], g = g_anillos(cortes)) })
  en3 <- sapply(anchos, function(a) a$g[a$hi >= 3][1])
  max9 <- sapply(anchos, function(a) max(a$g[a$hi <= 9]))
  dmin9 <- min(rd); cerca5 <- sum(rd <= 5) / 2
  si(anchos[[1]]$g[1] == 0 && anchos[[2]]$g[1] == 0, "E9: el primer anillo de 1 y de 2 dm ya no está vacío")
  si(all(max9 < 1), "E9: la lectura dice que hasta 9 dm ningún anillo de los tres anchos llega a 1")
  si(max(en3) - min(en3) > 0.25 && en3[3] < 0.5 && all(en3[1:2] >= 0.5), "E9: a 3 dm ya no depende del ancho decir «menos de la mitad»")
  si(dmin9 > 2.2, "E9: hay parejas a menos de 2.2 dm")
  E$e9 <- uno("Qué se puede escribir a corta distancia", 9,
    paste("Con los pinos suecos (ventana 96×100 dm), calcula g por anillos: para cada anillo (lo, hi], suma los pesos",
          "de traslación de las parejas ordenadas con lo < d ≤ hi, multiplica por |W|/(n(n−1)) y divide por",
          "π(hi² − lo²), sin suavizar. (a) Dibuja g de 0 a 24 dm con anillos de 1, 2 y 3 dm y da los valores con anillos",
          "de 2 dm. (b) Da la distancia mínima entre dos pinos y cuántas parejas hay a 5 dm o menos. (c) Un informe dice",
          "«a 3 dm hay menos de la mitad de las parejas que al azar». Lee g en el anillo que contiene los 3 dm con los",
          "tres anchos y decide qué frase sobre las distancias cortas se sostiene con los tres."),
    "g = 0 en un anillo dice que no se observó ninguna pareja, no que sea imposible. El ancho del anillo es una decisión: cámbialo y mira cuánto se mueve el número.",
    list(fila("(a) g en los anillos de 2 dm, de 0 a 8", junta(f3(g2[1:4]))),
         fila("(a) g en los anillos de 2 dm, de 8 a 16", junta(f3(g2[5:8]))),
         fila("(a) g en los anillos de 2 dm, de 16 a 24", junta(f3(g2[9:12]))),
         fila("(b) Distancia mínima entre dos pinos (dm)", r10(dmin9)),
         fila("(b) Parejas a 5 dm o menos", as.integer(cerca5)),
         fila("(c) g en el anillo que contiene 3 dm: anchos 1 · 2 · 3 dm", junta(f3(en3))),
         fila("(c) Mayor g en los anillos que terminan en 9 dm o antes: anchos 1 · 2 · 3", junta(f3(max9)))),
    list(g2 = I(r10(g2)), dmin = r10(dmin9), parejas5 = as.integer(cerca5), en3 = I(r10(en3)), max9 = I(r10(max9))),
    paste(sprintf(paste("«Menos de la mitad» depende del anillo: a 3 dm g vale %s, %s o %s según el ancho, y ahí hay muy",
                        "pocas parejas: %d a 5 dm o menos."), f2(en3[1]), f2(en3[2]), f2(en3[3]), as.integer(cerca5)),
          sprintf(paste("Lo que aguanta los tres anchos: no se observa ningún par a menos de %s dm (%s cm), y en todos los",
                        "anillos que terminan en 9 dm o antes hay menos parejas que las esperadas bajo CSR (g ≤ %s);",
                        "cuánto menos no se puede decir con una sola cifra."), f1(dmin9), mil(10 * dmin9), f2(max(max9))),
          "Que no se observe ningún par no quiere decir que no pueda haberlo. Si el déficit es más que azar lo decide un test global sobre las simulaciones (ejercicio 11)."))

  # -------------------------------------------------------------------
  # E10 · módulo 10 · las vecinas que el archivo no trae
  # -------------------------------------------------------------------
  message("  E10 · las vecinas que el archivo no trae")
  xy10 <- ofi[dentro_de(ofi, URB), ]
  p10 <- ppp(xy10[, 1], xy10[, 2], window = URB); n10 <- npoints(p10)
  al_per <- bdist.points(p10)
  al_dc <- bdist.points(ppp(xy10[, 1], xy10[, 2], window = DC))
  b10 <- lapply(c(500, 1000, 3000), function(r) {
    completas <- al_dc > r; centros <- al_per > r
    cp <- closepairs(p10, r)
    w <- edge.Trans(p10[cp$i], p10[cp$j], W = URB, paired = TRUE)
    dentro <- tabulate(cp$i, n10)
    restr <- sum(w[centros[cp$i]]) / sum(centros)
    real <- sapply(seq_len(n10), function(k) sum((ofi[, 1] - p10$x[k])^2 + (ofi[, 2] - p10$y[k])^2 <= r^2) - 1)
    list(r = r, completas = sum(completas), incompletas = sum(!completas), centros = sum(centros),
         crudo = r10(mean(dentro)), borde = r10(mean(dentro[centros])), trans = r10(sum(w) / n10),
         archivo = r10(mean(real)), crudo_c = r10(mean(dentro[completas])),
         restringida = r10(restr), reales_c = r10(mean(real[completas])),
         reales_borde = r10(mean(real[centros])), borde_en_completas = sum(centros & !completas) == 0)
  })
  c10 <- function(c) sapply(b10, `[[`, c)
  lam_resto <- E$e2$solucion$lambda_km2[2]; lam_urb <- E$e2$solucion$lambda_km2[1]
  si(all(c10("crudo_c") <= c10("reales_c")) && all(c10("reales_c") - c10("crudo_c") < 1),
     "E10: en las sedes completas la sin corregir ya no queda junto a la real")
  si(c10("restringida")[3] > 1.15 * c10("borde")[3] && c10("trans")[3] > c10("archivo")[3],
     "E10: la traslación restringida ya no se pasa de lo que cuentan sus centros")
  si(all(abs(c10("borde") - c10("reales_borde")) < 1e-9) && all(c10("borde_en_completas")),
     "E10: la de borde ya no coincide con lo que hay en sus centros")
  si(c10("borde")[3] > c10("reales_c")[3], "E10: los centros de borde ya no tienen más vecinas que las completas")
  si(lam_resto < lam_urb / 10, "E10: fuera del perímetro, dentro del Distrito, ya no hay muchas menos sedes")
  si(max(al_per) > 3000, "E10: la de borde ya no existe a 3 km")
  trio <- function(c) junta(f3(c10(c)))
  E$e10 <- uno("Las vecinas que el archivo no trae", 10,
    paste(sprintf("Toma las sedes oficiales dentro del perímetro urbano (n = %s).", mil(n10)),
          "El archivo trae las sedes de Bogotá, no las de los municipios de al lado. Para r = 500, 1000 y 3000 m",
          "calcula el número medio de vecinas oficiales por sede: (i) sin corregir (solo las de dentro del perímetro);",
          "(ii) de borde (solo como centros las sedes a más de r del contorno del perímetro); (iii) de traslación: la",
          "suma de los pesos de las parejas ordenadas de todas las sedes entre su número; (iv) las que trae el archivo,",
          "incluidas las de fuera del perímetro. (a) Calcula las cuatro sobre todas las sedes (la de borde, con los",
          "centros que le queden) y da la distancia más allá de la cual la de borde no existe. (b) ¿Para cuántas sedes",
          "cabe entero el disco de radio r dentro del Distrito Capital? Repite (i) y (iv) solo sobre ellas. ¿Qué es",
          "la cifra (iv) para las demás? Aplica además la (iii) solo a las sedes cuyo disco de 3000 m cabe entero en",
          "el perímetro, a las que no les falta ninguna vecina, y compárala con lo que cuentan. (c) Decide qué escribes como «sedes oficiales que tiene a 3 km, en",
          "promedio, una sede oficial», y qué cifra usarías para comparar contra CSR dentro del perímetro."),
    "Una cuenta de vecinas «reales» solo es real donde el archivo llega. De las cuatro cifras, mira cuáles se pueden restringir a unos centros y cuál solo vale para todos.",
    list(fila("(a) Sin corregir, todas (500 · 1000 · 3000 m)", trio("crudo")),
         fila("(a) De borde", trio("borde")), fila("(a) Centros de la de borde", junta(c10("centros"))),
         fila("(a) Traslación, todas", trio("trans")), fila("(a) Las que trae el archivo, todas", trio("archivo")),
         fila("(a) Mayor distancia de una sede al contorno (m)", as.integer(round(max(al_per)))),
         fila("(b) Sedes con el disco entero en el Distrito", junta(c10("completas"))),
         fila("(b) Sedes con el disco cortado", junta(c10("incompletas"))),
         fila("(b) En las de disco entero: sin corregir", trio("crudo_c")),
         fila("(b) En las de disco entero: reales", trio("reales_c")),
         fila("(b) Sedes con el disco de 3 km dentro del perímetro", c10("centros")[3]),
         fila("(b) En ellas: vecinas contadas · «traslación» solo sobre ellas",
              junta(f1(c(c10("borde")[3], c10("restringida")[3])))),
         fila("(c) Para escribir, a 3 km", sprintf("al menos %s; %s donde se puede contar",
                                                   f1(c10("archivo")[3]), f1(c10("reales_c")[3]))),
         fila("(c) Para comparar contra CSR dentro del perímetro", "una corregida, igual en el dato y en las simulaciones")),
    list(n = n10, max_borde = r10(max(al_per)), por_r = b10),
    paste(sprintf(paste("Solo en las sedes cuyo disco cabe en el Distrito se sabe cuántas vecinas hay: %s a 3 km, en %s",
                        "de las %s."), f1(c10("reales_c")[3]), mil(c10("completas")[3]), mil(n10)),
          sprintf("Para las otras %s la cuenta es una cota inferior, y por eso el %s de todas es un «al menos».",
                  mil(c10("incompletas")[3]), f1(c10("archivo")[3])),
          sprintf("En las mismas %s, la sin corregir (%s) queda junto a la real.", mil(c10("completas")[3]),
                  f1(c10("crudo_c")[3])),
          sprintf(paste("La traslación, sobre las %s, da %s: no es una cuenta de vecinas que existan, sino lo que habría",
                        "si el patrón siguiera igual fuera del perímetro, y el archivo solo da «al menos %s»."),
                  mil(n10), f1(c10("trans")[3]), f1(c10("archivo")[3])),
          sprintf(paste("Tampoco se restringe a unos centros: en las %s sedes cuyo disco de 3 km cabe en el perímetro no",
                        "falta nada y se cuentan %s vecinas, y la «traslación» aplicada solo a ellas da %s. El peso depende",
                        "del desplazamiento de la pareja, no de si a ese centro le falta disco: la corrección vale para la",
                        "suma sobre todas las sedes."), c10("centros")[3], f1(c10("borde")[3]), f1(c10("restringida")[3])),
          "La sin corregir no queda por eso como buen estimador de K: la comparación es de estas sedes y de este archivo.",
          sprintf(paste("La de borde cuenta bien en sus %d centros (coincide con la real), pero son sedes interiores, con más",
                        "vecinas (%s), y no representan a las demás."), c10("centros")[3], f1(c10("borde")[3])),
          sprintf("Se escribe: «al menos %s sedes oficiales en promedio; %s en las %s sedes en que se puede contar».",
                  f1(c10("archivo")[3]), f1(c10("reales_c")[3]), mil(c10("completas")[3])),
          "Para contrastar contra CSR dentro del perímetro se usa una cifra corregida, la misma en el dato y en las simulaciones, porque ahí la pregunta es por el patrón dentro de esa ventana."))

  # -------------------------------------------------------------------
  # E11 · módulo 11 · declarar antes de mirar
  # -------------------------------------------------------------------
  message("  E11 · declarar antes de mirar")
  d11 <- patron("swedishpines")
  p11 <- ppp(d11$x, d11$y, window = owin(c(0, 96), c(0, 100)))
  r11 <- seq(0, 24, by = 0.25)
  banda <- function(f) {
    set.seed(SEMILLA)
    envelope(p11, f, nsim = 999, nrank = 25, correction = "translate", r = r11, fix.n = TRUE, savefuns = TRUE,
             verbose = FALSE)
  }
  L11 <- banda(Lest); K11 <- banda(Kest)
  fuera <- L11$obs < L11$lo | L11$obs > L11$hi
  bajo <- L11$obs < L11$lo
  pd <- function(e, h) dclf.test(e, rinterval = c(0, h), verbose = FALSE)$p.value
  p_L12 <- pd(L11, 12); p_L24 <- pd(L11, 24); p_K12 <- pd(K11, 12); p_K24 <- pd(K11, 24)
  azar_de <- function(e) {
    sim <- as.matrix(as.data.frame(attr(e, "simfuns")))[, -1]
    k <- match(c(3, 12, 24), e$r)
    list(sd = I(r10(apply(sim[k, ], 1, sd))), desv = I(r10((e$obs - e$theo)[k])))
  }
  aK <- azar_de(K11); aL <- azar_de(L11)
  # la suma de cuadrados de K, partida en r <= 12 y r > 12: lo observado frente a las 999 simulaciones
  simK <- as.matrix(as.data.frame(attr(K11, "simfuns")))[, -1]
  suma_K <- function(f, h) { m <- K11$r <= h; sum((f[m] - K11$theo[m])^2) }
  obs12 <- suma_K(K11$obs, 12); obs24 <- suma_K(K11$obs, 24)
  sim12 <- apply(simK, 2, suma_K, h = 12); sim24 <- apply(simK, 2, suma_K, h = 24)
  lejos_obs <- 1 - obs12 / obs24; lejos_sim <- 1 - sum(sim12) / sum(sim24)
  q95 <- c(quantile(sim12, 0.95, names = FALSE), quantile(sim24, 0.95, names = FALSE))
  si(lejos_obs < 0.3 && lejos_sim > 0.85 && q95[2] / q95[1] > 10 && obs24 / obs12 < 1.5,
     "E11: las distancias largas ya no agrandan el umbral sin agrandar lo observado")
  si(sum(fuera) == sum(bajo) && sum(bajo) > 0, "E11: la banda puntual ya no se sale solo por debajo")
  si(p_L12 < 0.01 && p_L24 < 0.05 && p_K12 < 0.05 && p_K24 > 0.1, "E11: las cuatro versiones del DCLF ya no dan 3 rechazos y una K completa que no")
  si(aK$sd[3] / aK$sd[1] > 8 && aL$sd[3] / aL$sd[1] < 2 && abs(aK$desv[3]) < abs(aK$desv[2]),
     "E11: el mecanismo que explica la K completa ya no se mide")
  E$e11 <- uno("Declarar antes de mirar", 11,
    paste("Con los pinos suecos, el análisis se fija aquí: estadístico DCLF sobre L, r entre 0 y 12 dm (la pregunta es",
          "si los árboles se apartan del azar a corta distancia), 999 simulaciones de CSR con n = 71 fijo, corrección de",
          "traslación y semilla 2026. (a) Dibuja L(r) − r con la banda puntual del 95 % (rango 25 de 999) en r = 0, 0.25,",
          "…, 24 y cuenta en cuántos de los 97 valores queda fuera y por qué lado. (b) Da el p de ese análisis. (c)",
          "Calcula además el DCLF sobre L en [0, 24] y sobre K en [0, 12] y [0, 24]. ¿Cambia alguna conclusión al 5 %?",
          "Para explicarlo, mide cuánto se mueven K y L entre simulaciones en r = 3, 12 y 24, y cuánto se aparta lo",
          "observado. (d) Si ya hiciste los ejercicios 6 y 9, ¿el p de (b) sigue valiendo como declaración previa? ¿Qué",
          "haría falta?"),
    "El p que decide es el que se eligió antes de ver los datos. Pregúntate qué habías visto de estos árboles antes de leer el enunciado.",
    list(fila("(a) Valores de r fuera de la banda (de 97, todos por debajo)", as.integer(sum(fuera))),
         fila("(a) Desde y hasta (dm)", paste(range(r11[fuera]), collapse = " · ")),
         fila("(b) p del análisis fijado: L en [0, 12]", signif(p_L12, 6)),
         fila("(c) L en [0, 24]", signif(p_L24, 6)), fila("(c) K en [0, 12]", signif(p_K12, 6)),
         fila("(c) K en [0, 24]", signif(p_K24, 6)),
         fila("(c) Desviación típica de K entre simulaciones, en r = 3 · 12 · 24", junta(f3(aK$sd))),
         fila("(c) K observada − teórica en esos r", junta(menos(f3(aK$desv)))),
         fila("(c) Desviación típica de L, en r = 3 · 12 · 24", junta(f3(aL$sd))),
         fila("(c) L observada − teórica en esos r", junta(menos(f3(aL$desv)))),
         fila("(c) Parte de la suma de K que ponen las r mayores que 12 dm: observado · simulaciones",
              sprintf("%.0f %% · %.0f %%", 100 * lejos_obs, 100 * lejos_sim)),
         fila("(c) Cuantil 95 de la suma de K entre simulaciones: [0, 12] · [0, 24]", junta(sprintf("%.0f", q95))),
         fila("(c) Suma de K observada: [0, 12] · [0, 24]", junta(sprintf("%.0f", c(obs12, obs24)))),
         fila("(d) ¿Vale como declaración previa?", "no: se rotula exploratorio")),
    list(fuera = as.integer(sum(fuera)), por_debajo = as.integer(sum(bajo)), r_desde = r10(min(r11[fuera])),
         r_hasta = r10(max(r11[fuera])), p_L12 = signif(p_L12, 6), p_L24 = signif(p_L24, 6),
         p_K12 = signif(p_K12, 6), p_K24 = signif(p_K24, 6), sd_K = aK$sd, desv_K = aK$desv, sd_L = aL$sd,
         desv_L = aL$desv, lejos_obs = r10(lejos_obs), lejos_sim = r10(lejos_sim), q95 = I(r10(q95)),
         suma_obs = I(r10(c(obs12, obs24))), nsim = 999L),
    paste(sprintf(paste("Con el análisis fijado, p = %s, y L queda por debajo de lo que da CSR, en la dirección de la",
                        "regularidad. Tres de las cuatro versiones rechazan; K sobre [0, 24] no."), f3(p_L12)),
          sprintf(paste("La causa se ve medida: la desviación típica de K entre simulaciones es %s veces mayor en r = 24",
                        "que en r = 3 (la de L, %s veces). En [0, 24] el %s %% de la suma de las simulaciones lo ponen las r",
                        "mayores que 12 dm, y en lo observado solo el %s %%. Al pasar de [0, 12] a [0, 24], el cuantil 95 de las",
                        "simulaciones se multiplica por %s y lo observado por %s. Las distancias largas agrandan la vara con que se mide, no la señal."),
                  round(aK$sd[3] / aK$sd[1]), f1(aL$sd[3] / aL$sd[1]), sprintf("%.0f", 100 * lejos_sim),
                  sprintf("%.0f", 100 * lejos_obs), f1(q95[2] / q95[1]), f2(obs24 / obs12)),
          "(d) No: quien hizo los ejercicios 6 y 9 ya sabe que el patrón es regular y a qué distancias, y el orden en que aparecen las líneas en la pantalla no lo borra. El p se rotula exploratorio. Para confirmarlo haría falta otra parcela del mismo tipo de bosque, no vista, con este mismo análisis escrito antes y corrido una vez.",
          "El test no dice por qué los árboles guardan distancia, y contar valores fuera de la banda no es un contraste."))

  # -------------------------------------------------------------------
  # Las células del módulo 11: tres p del mismo contraste, con dos elecciones distintas. Antes eran un ejercicio;
  # desde R5 · T5.2 son solo cifra del módulo.
  # -------------------------------------------------------------------
  message("  M11 · los tres p de las células")
  data(cells)
  set.seed(4128L)
  env_c <- envelope(cells, Kest, nsim = 999L, correction = PPP_CORR, savefuns = TRUE, verbose = FALSE)
  rmax <- max(env_c$r)
  set.seed(4128L)
  env_l <- envelope(cells, Lest, nsim = 999L, correction = PPP_CORR, savefuns = TRUE, verbose = FALSE)
  E$m11_celulas <- list(
    nsim = 999L, correccion = PPP_CORR,
    dclf_K_completo = signif(dclf.test(env_c, rinterval = c(0, rmax))$p.value, 6),
    dclf_K_corto = signif(dclf.test(env_c, rinterval = c(0, 0.4 * rmax))$p.value, 6),
    dclf_L = signif(dclf.test(env_l)$p.value, 6))
  si(E$m11_celulas$dclf_K_completo > 0.05 && E$m11_celulas$dclf_L < 0.01,
     "M11: la frase dice que se pasa de no rechazar a rechazar al máximo")

  # El módulo 3 dice que la corrección de Donnelly no existe para el perímetro urbano (antes lo decía un ejercicio).
  con_donnelly <- "Donnelly" %in% names(suppressWarnings(clarkevans(p10)))
  si(!con_donnelly && "Donnelly" %in% names(clarkevans(cells)),
     "M3: la corrección de Donnelly ya no depende de que la ventana sea un rectángulo")
  E$m3_borde <- list(donnelly_en_bogota = con_donnelly)

  E$meta <- list(capitulo = 4L, semilla = SEMILLA, n_ejercicios = 11L, correccion = PPP_CORR, nsim = 999L,
                 generado = format(Sys.Date()))
  txt4 <- jsonlite::toJSON(E, auto_unbox = TRUE, digits = 10, null = "null", na = "null")
  if (grepl('"NA"', txt4, fixed = TRUE))
    stop("cap4_soluciones.json: hay NA escritos como la cadena \"NA\"")
  writeLines(txt4, file.path(SALIDAS, "cap4_soluciones.json"), useBytes = TRUE)
  message(sprintf("  cap4_soluciones.json: %.1f KB",
                  file.size(file.path(SALIDAS, "cap4_soluciones.json")) / 1024))
  invisible(E)
}

# =====================================================================
# CAPÍTULO 5 — «Intensidad por núcleos y modelamiento de procesos puntuales»
# =====================================================================
solucion_cap5 <- function() {
  message("Capítulo 5 · los cinco ejercicios guiados")
  suppressPackageStartupMessages({
    library(spatstat); library(spatstat.data); library(data.table)
  })
  source(file.path(AQUI, "puntual.R"))
  set.seed(SEMILLA)
  E <- list()

  # CINCO Y NO CUATRO: el capítulo cubre las semanas 8 a 10. Es la
  # decisión 1 de Javier del 2026-08-28, en la Fase 3 del plan.
  #
  # Y LOS CINCO TRABAJAN SOBRE PATRONES CANÓNICOS, NO SOBRE BOGOTÁ. No es
  # capricho: los módulos ya enseñaron cada hallazgo sobre el dato
  # colombiano, y repetirlo ahí sería pedir que se recite. Un hallazgo
  # que solo aparece donde te lo enseñaron es una anécdota; el ejercicio
  # pide encontrarlo en otro sitio, que es lo que lo convierte en método.
  data(japanesepines); data(redwood); data(swedishpines); data(chorley); data(cells)

  # UNA RESPUESTA POR CADA PREGUNTA DEL ENUNCIADO (M5 de la segunda
  # revisión, 2026-09-24). Hasta entonces la solución publicaba los pasos
  # y una lectura final, y los enunciados hacían preguntas que ni los pasos
  # ni la lectura contestaban: el ejercicio 2 pedía «di cuál, por qué» y la
  # respuesta vivía en `cual_conserva` y `por_que`, dos campos que ninguna
  # página leía; el 3 pedía «di si su z es coherente» y no lo decía nadie;
  # el 1 pedía «encuéntralo» y la tabla solo contaba cuántos chocaron.
  #
  # Cada respuesta se ancla a su pregunta con `pide`, un trozo LITERAL del
  # enunciado, y la página lo publica como encabezado de la respuesta. Si
  # alguien reescribe el enunciado, la respuesta se queda sin ancla y esto
  # se para. `sin_contestar()` mira el otro lado: que cada demanda del
  # enunciado —«di», «explica», «encuentra», «contesta», «compara» y cada
  # «¿»— caiga dentro de alguna respuesta. Lo que no puede mirar son las
  # demandas que no llevan verbo propio («di cuál, POR QUÉ…»): esas se
  # contestan igual, pero nadie más que quien escribe las vigila.
  responde <- function(enunciado, pide, respuesta) {
    if (!grepl(pide, enunciado, fixed = TRUE))
      stop("una respuesta no encuentra su pregunta en el enunciado: «", pide, "»")
    list(pide = pide, respuesta = respuesta)
  }
  DEMANDA <- "(*UCP)(?<!\\p{L})(?:[Dd]i|[Ee]xplica|[Ee]ncuéntralo|[Ee]ncuentra|[Cc]ontesta|[Cc]ompara)(?!\\p{L})|¿"
  sin_contestar <- function(e) {
    en <- e$enunciado
    ini <- vapply(e$solucion$respuestas, function(r)
      as.integer(regexpr(r$pide, en, fixed = TRUE)), integer(1))
    fin <- ini + vapply(e$solucion$respuestas, function(r) nchar(r$pide), integer(1)) - 1L
    m <- gregexpr(DEMANDA, en, perl = TRUE)[[1]]
    largo <- attr(m, "match.length")
    fuera <- character(0)
    for (i in seq_along(m)) {
      if (m[i] < 0) break
      dentro <- any(ini <= m[i] & m[i] <= fin)
      # «Contesta: ¿…?» — la demanda que presenta a otra queda contestada
      # si una respuesta empieza detrás de ella en la misma frase.
      tras <- substr(en, m[i] + largo[i], m[i] + largo[i])
      if (!dentro && tras == ":") {
        resto <- ini[ini > m[i]]
        dentro <- length(resto) > 0 &&
          !grepl(".", substr(en, m[i], min(resto)), fixed = TRUE)
      }
      if (!dentro) fuera <- c(fuera, substr(en, m[i], m[i] + largo[i] + 30L))
    }
    fuera
  }

  # -------------------------------------------------------------------
  # E1 · El selector que no seleccionó
  # -------------------------------------------------------------------
  message("  E1 · el selector que no seleccionó")
  cuatro <- function(p) {
    f <- list(diggle = bw.diggle, ppl = bw.ppl, CvL = bw.CvL,
              scott = function(q) bw.scott(q)[1])
    out <- lapply(names(f), function(n) {
      aviso <- NA_character_
      v <- withCallingHandlers(as.numeric(f[[n]](p)),
        warning = function(w) { aviso <<- conditionMessage(w); invokeRestart("muffleWarning") })
      list(selector = n, sigma = r10(v),
           choco = !is.na(aviso) && grepl("end of interval", aviso, fixed = TRUE))
    })
    setNames(out, names(f))
  }
  s_jp <- cuatro(japanesepines); s_rw <- cuatro(redwood); s_sp <- cuatro(swedishpines)
  raz <- function(s) { v <- sapply(s, function(z) z$sigma); r10(max(v) / min(v)) }
  todos <- list(japanesepines = s_jp, redwood = s_rw, swedishpines = s_sp)
  chocaron <- sum(sapply(c(s_jp, s_rw, s_sp), function(z) z$choco))
  # «Uno de los doce valores», dice el enunciado: ni cero ni dos.
  if (length(unlist(lapply(todos, function(s) lapply(s, `[[`, "sigma")))) != 12L || chocaron != 1L)
    stop("E1: el enunciado habla de UNO de doce valores y chocaron ", chocaron)

  # EL QUE CHOCÓ, con nombre. La tabla solo decía cuántos, y el enunciado
  # pide encontrarlo.
  cual <- unlist(lapply(names(todos), function(pn) {
    z <- Filter(function(s) s$choco, todos[[pn]])
    if (length(z)) list(patron = pn, selector = z[[1]]$selector, sigma = z[[1]]$sigma)
  }), recursive = FALSE)
  p_ch <- get(cual$patron)
  tope_ch <- diameter(Window(p_ch)) / 2
  if (abs(cual$sigma - tope_ch) > 1e-6)
    stop("E1: el que chocó ya no devuelve la mitad del diámetro de su ventana")
  # La respuesta dice «en el cuadrado unidad, la mitad de la diagonal».
  if (!is.rectangle(Window(p_ch)) ||
      any(abs(c(diff(Window(p_ch)$xrange), diff(Window(p_ch)$yrange)) - 1) > 1e-12))
    stop("E1: la ventana del que chocó ya no es el cuadrado unidad y la respuesta lo dice")
  # Y es él quien pone el mayor cociente: sin él, su patrón pasa al menor.
  v_ch <- setNames(sapply(todos[[cual$patron]], `[[`, "sigma"), names(todos[[cual$patron]]))
  otros_v <- v_ch[names(v_ch) != cual$selector]
  raz_sin <- r10(max(otros_v) / min(otros_v))
  raz_otros <- sapply(setdiff(names(todos), cual$patron), function(pn) raz(todos[[pn]]))
  if (raz(todos[[cual$patron]]) <= max(raz_otros) || raz_sin >= min(raz_otros))
    stop("E1: el selector que chocó ya no decide qué patrón discrepa más y cuál menos")
  # ¿Hay un óptimo más allá del tope? Se le ensancha el intervalo y se mira
  # si vuelve a chocar. El 0.01 de abajo es el de spatstat en el cuadrado
  # unidad, que la guarda de arriba ya exige.
  TOPE_ANCHO <- 20
  aviso_ancho <- NA_character_
  s_ancho <- withCallingHandlers(
    as.numeric(get(paste0("bw.", cual$selector))(p_ch, srange = c(0.01, TOPE_ANCHO))),
    warning = function(w) { aviso_ancho <<- conditionMessage(w); invokeRestart("muffleWarning") })
  if (abs(s_ancho - TOPE_ANCHO) > 1e-6 || is.na(aviso_ancho) ||
      !grepl("end of interval", aviso_ancho, fixed = TRUE))
    stop("E1: con el intervalo ensanchado el selector ya encuentra un óptimo, y la respuesta dice que no")
  sel_ch <- paste0("bw.", cual$selector)

  en1 <- paste(
    "Calcula los cuatro selectores de ancho de banda —`bw.diggle`,",
    "`bw.ppl`, `bw.CvL` y `bw.scott`, de este el primero de los dos anchos",
    "que devuelve (`sigma.x`), como en el módulo 3— sobre `japanesepines`,",
    "`redwood` y `swedishpines`. Da el cociente entre el mayor y el menor en",
    "cada patrón. Uno de los doce valores NO es un óptimo: es el extremo",
    "del intervalo en el que el selector buscaba, y R lo dice en un",
    "aviso que su valor de retorno no delata. Encuéntralo, di cómo lo",
    "reconociste y explica por qué publicar ese número como «el ancho",
    "óptimo» sería falso.")
  E$e1 <- list(
    titulo = "El selector que no seleccionó",
    enunciado = en1,
    pasos = list(
      list(paso = "Cociente mayor/menor en japanesepines", valor = raz(s_jp)),
      list(paso = "Cociente mayor/menor en redwood", valor = raz(s_rw)),
      list(paso = "Cociente mayor/menor en swedishpines", valor = raz(s_sp)),
      list(paso = "Selectores que chocaron con su intervalo", valor = chocaron),
      list(paso = sprintf("sigma de %s en %s, el que chocó", sel_ch, cual$patron),
           valor = cual$sigma),
      list(paso = "Tope de su intervalo: medio diámetro de la ventana", valor = r10(tope_ch)),
      list(paso = sprintf("sigma de %s con el tope subido a %s", sel_ch, TOPE_ANCHO),
           valor = r10(s_ancho)),
      list(paso = sprintf("Cociente mayor/menor en %s sin %s", cual$patron, sel_ch),
           valor = raz_sin)),
    solucion = list(
      japanesepines = unname(s_jp), redwood = unname(s_rw), swedishpines = unname(s_sp),
      razones = list(japanesepines = raz(s_jp), redwood = raz(s_rw), swedishpines = raz(s_sp)),
      n_chocaron = chocaron,
      chocado = list(patron = cual$patron, selector = cual$selector, sigma = cual$sigma,
                     tope = r10(tope_ch), tope_ancho = TOPE_ANCHO, sigma_ancho = r10(s_ancho),
                     razon_sin = raz_sin),
      respuestas = list(
        responde(en1, "Encuéntralo", sprintf(paste(
          "Es `%s` sobre `%s`. Devuelve exactamente el tope del intervalo en que",
          "buscaba, que spatstat fija en la mitad del diámetro de la ventana —en el",
          "cuadrado unidad, la mitad de la diagonal—. Y es él quien pone el mayor de",
          "los tres cocientes: sin él, el de `%s` pasa a ser el menor."),
          sel_ch, cual$patron, cual$patron)),
        responde(en1, "di cómo lo reconociste", paste(
          "Por dos señales que el número no lleva encima: el aviso de R, que dice que",
          "el criterio se maximizó en el extremo derecho del intervalo, y la",
          "coincidencia exacta con ese extremo. El valor en sí es finito y tiene el",
          "aspecto de cualquiera de los otros once.")),
        responde(en1, "explica por qué publicar ese número como «el ancho óptimo» sería falso",
          paste(
          "Porque no es un óptimo: es el sitio donde se dejó de buscar. Si se le",
          "ensancha el intervalo, vuelve a devolver el tope nuevo, como enseña la",
          "tabla: el criterio sigue mejorando al abrir el núcleo, que es su forma de",
          "decir que para este patrón la mejor intensidad es una constante. No hay",
          "ancho que publicar."))),
      lectura = paste(
        "Un selector de ancho se lee con sus avisos: el número que devuelve no",
        "distingue entre haber encontrado un óptimo y haberse quedado sin",
        "intervalo.")))
  if (length(f <- sin_contestar(E$e1)))
    stop("E1: el enunciado pregunta y nadie contesta: ", paste(f, collapse = " | "))

  # -------------------------------------------------------------------
  # E2 · La masa que se escapa
  # -------------------------------------------------------------------
  message("  E2 · la masa que se escapa")
  integra <- function(im) { v <- as.numeric(im$v); v <- v[is.finite(v)]
                            sum(v) * im$xstep * im$ystep }
  SG <- c(0.5, 1, 2)
  # La rejilla FINA es la prueba de que el residuo de Diggle es de la
  # rejilla y no del método: si lo fuera del método, afinarla no lo movería.
  REJ_FINA <- 512L
  masas <- lapply(SG, function(s) {
    con <- density(chorley, sigma = s); sin <- density(chorley, sigma = s, edge = FALSE)
    dig <- density(chorley, sigma = s, diggle = TRUE)
    dig_f <- density(chorley, sigma = s, diggle = TRUE, dimyx = REJ_FINA)
    n <- npoints(chorley)
    list(sigma = s,
         defecto_pct = r10(100 * (integra(con) / n - 1)),
         diggle_pct = r10(100 * (integra(dig) / n - 1)),
         sin_corregir_pct = r10(100 * (integra(sin) / n - 1)),
         rejilla = dim(dig)[2], diggle_fina_pct = r10(100 * (integra(dig_f) / n - 1)))
  })
  # Relativa, no absoluta: en chorley el residuo de Diggle llega a 2e-4 %
  # —discretización de la rejilla— y en Kennedy no llega a 1e-6 %. Lo que
  # se afirma, y lo que vale en los dos, es que está órdenes de magnitud
  # más cerca que el defecto: MÁS DE MIL VECES, dice la respuesta.
  col <- function(k) sapply(masas, `[[`, k)
  if (min(abs(col("defecto_pct"))) / max(abs(col("diggle_pct"))) <= 1000)
    stop("E2: la corrección de Diggle ya no está mil veces más cerca que el defecto en chorley")
  if (any(abs(col("diggle_fina_pct")) >= abs(col("diggle_pct"))))
    stop("E2: afinar la rejilla ya no encoge el residuo de Diggle, y la respuesta dice que es de la rejilla")
  # «Se alejan de n en sentidos opuestos, y más cuanto más se abre»; «la
  # fuga crece más deprisa que el exceso».
  if (any(col("defecto_pct") <= 0) || any(diff(col("defecto_pct")) <= 0) ||
      any(col("sin_corregir_pct") >= 0) || any(diff(col("sin_corregir_pct")) >= 0) ||
      any(abs(col("sin_corregir_pct")) <= abs(col("defecto_pct"))))
    stop("E2: el defecto ya no se pasa y la fuga ya no pierde, cada vez más, y la respuesta lo dice")

  en2 <- paste(
    "Sobre `chorley` —1 036 puntos en una ventana poligonal— estima la",
    "intensidad por núcleos con sigma = 0.5, 1 y 2, de tres formas: sin",
    "corregir el borde, con la corrección por defecto de `density.ppp` y",
    "con `diggle = TRUE`. Integra cada superficie sobre la ventana y",
    "compárala con n. Una de las tres devuelve n exactamente a los tres",
    "anchos. Di cuál, por qué, y qué le pasa a las otras dos cuando el",
    "núcleo se abre. Después contesta: si publicaras el mapa de calor",
    "de cualquiera de las tres, ¿se notaría la diferencia mirándolo?")
  E$e2 <- list(
    titulo = "La masa que se escapa",
    enunciado = en2,
    pasos = c(
      lapply(masas, function(m) list(
        paso = sprintf("sigma = %.1f · error de la corrección por defecto (%%)", m$sigma),
        valor = m$defecto_pct)),
      lapply(masas, function(m) list(
        paso = sprintf("sigma = %.1f · fuga sin corregir (%%)", m$sigma),
        valor = m$sin_corregir_pct)),
      list(
        # Etiquetas CORTAS a propósito: la tabla no parte la cabecera de
        # fila en el teléfono, y una de 91 caracteres la llevaba de 411 a
        # 626 px, con el valor fuera de la pantalla.
        list(paso = sprintf("|Error| máximo de diggle = TRUE, rejilla %d × %d (%%)",
                            masas[[1]]$rejilla, masas[[1]]$rejilla),
             valor = r10(max(abs(col("diggle_pct"))))),
        list(paso = sprintf("El mismo, con rejilla %d × %d (%%)", REJ_FINA, REJ_FINA),
             valor = r10(max(abs(col("diggle_fina_pct"))))))),
    solucion = list(
      tabla = masas,
      rejilla_fina = REJ_FINA,
      cual_conserva = "diggle",
      respuestas = list(
        responde(en2, "Di cuál", paste(
          "La de `diggle = TRUE`, a los tres anchos. Lo que la separa de n es de la",
          "rejilla sobre la que se suma la integral, no del método: al afinarla,",
          "encoge —los dos últimos pasos de la tabla—, y aun con la rejilla por",
          "defecto es más de mil veces más pequeño que el error de la corrección",
          "por defecto.")),
        responde(en2, "por qué", paste(
          "La corrección por defecto divide en el punto donde se ESTIMA; la de",
          "Diggle divide en el punto DONDE ESTÁ EL DATO, así que cada punto",
          "aporta exactamente 1 a la integral y el total es n por construcción.")),
        responde(en2, "qué le pasa a las otras dos cuando el núcleo se abre", paste(
          "Se alejan de n en sentidos opuestos, y más cuanto más se abre: la",
          "corrección por defecto se pasa —pone más masa de la que hay— y la",
          "superficie sin corregir se queda corta, porque la parte de cada núcleo",
          "que cae fuera de la ventana se pierde. La fuga crece más deprisa que el",
          "exceso: a los tres anchos, sin corregir se está más lejos de n.")),
        responde(en2, "¿se notaría la diferencia mirándolo?", paste(
          "No. Las tres superficies salen plausibles: la diferencia está en la masa",
          "total, que es una integral, y el ojo no integra."))),
      lectura = paste(
        "Una superficie de intensidad se publica diciendo con qué corrección de",
        "borde se hizo, porque el mapa no lo delata.")))
  if (length(f <- sin_contestar(E$e2)))
    stop("E2: el enunciado pregunta y nadie contesta: ", paste(f, collapse = " | "))

  # -------------------------------------------------------------------
  # E3 · La covariable que parecía mandar
  # -------------------------------------------------------------------
  message("  E3 · la covariable que parecía mandar")
  D5_m7_grad <- jsonlite::fromJSON("precalculo/salidas/cap5_datos.json")$m7$bei$pendiente$razon
  # `rhohat` ES ALEATORIO (el módulo 7 lo enseña: por defecto, `jitter = TRUE`
  # mueve un poco la covariable de cada punto). La semilla va JUSTO antes y el
  # enunciado lo dice, para que
  # el estudiante que la ponga saque la tabla cifra a cifra. Antes dependía
  # de que E1 y E2 no gastaran números aleatorios, que es cierto y frágil.
  set.seed(SEMILLA)
  rh <- rhohat(bei, bei.extra$grad)
  ok <- is.finite(rh$rho); x <- rh[[1]][ok]; y <- rh$rho[ok]
  vp <- bei.extra$grad[bei]
  q <- quantile(vp, c(0.05, 0.95)); b <- x >= q[1] & x <= q[2]
  razon_total <- max(y) / min(y); razon_bulto <- max(y[b]) / min(y[b])
  if (razon_total <= razon_bulto)
    stop("E3: la cola dejó de inflar la razón de rhohat en bei")
  # DÓNDE VIVEN el máximo y el mínimo de la curva entera: fuera del bulto,
  # y con casi ningún árbol más allá. «Ningún árbol más empinado que el
  # máximo» y «unos pocos por debajo del mínimo», dice la respuesta.
  x_max <- x[which.max(y)]; x_min <- x[which.min(y)]
  mas_empinados <- sum(vp > x_max); menos_empinados <- sum(vp < x_min)
  if (x_max <= q[[2]] || x_min >= q[[1]] || mas_empinados != 0L ||
      menos_empinados >= 0.01 * npoints(bei))
    stop("E3: el máximo y el mínimo de rho ya no viven en colas sin árboles")

  # LA z DEL ppm, y por qué no se compara con un cociente. Lo que sí se
  # compara es el cociente que el modelo IMPLICA entre los dos percentiles:
  # exp(coeficiente × ancho del bulto). Se queda del lado del bulto.
  f_grad <- ppm(bei ~ grad, data = bei.extra)
  b_grad <- unname(coef(f_grad)[2]); ee_grad <- unname(sqrt(diag(vcov(f_grad)))[2])
  z_grad <- b_grad / ee_grad
  raz_ppm <- exp(b_grad * (q[[2]] - q[[1]]))
  if (abs(log(raz_ppm / razon_bulto)) >= abs(log(raz_ppm / razon_total)))
    stop("E3: el cociente que implica ppm ya no está del lado del bulto")

  # LA MISMA z CON EL AGRUPAMIENTO EN CUENTA, que es el M2 de la revisión
  # llevado a `bei`: la z de `ppm` supone árboles independientes. Con `kppm`
  # el coeficiente no se mueve y el error estándar se multiplica por unas
  # diez; la z queda EN el umbral —por debajo con la corrección por
  # defecto, por encima con la de traslación—. Las dos, porque el E5 enseña
  # que la corrección de K mueve el ajuste, y aquí mueve el veredicto.
  z_crit <- qnorm(0.975)
  de_kppm <- function(...) {
    k <- kppm(bei ~ grad, "Thomas", data = bei.extra, ...)
    ee <- unname(sqrt(diag(vcov(k)))[2])
    list(coef = unname(coef(k)[2]), ee = ee, z = unname(coef(k)[2]) / ee)
  }
  kz_def <- de_kppm()
  kz_iso <- de_kppm(statargs = list(correction = "isotropic"))
  kz_tra <- de_kppm(statargs = list(correction = PPP_CORR))
  if (abs(kz_def$z - kz_iso$z) > 1e-9)
    stop("E3: la corrección por defecto de kppm ya no es la isotrópica, y la respuesta lo dice")
  infl <- c(kz_iso$ee, kz_tra$ee) / ee_grad
  if (any(abs(c(kz_iso$coef, kz_tra$coef) - b_grad) > 1e-8) || any(infl < 8 | infl > 13) ||
      !(kz_iso$z < z_crit && z_crit < kz_tra$z))
    stop("E3: la z de kppm ya no cae unas diez veces hasta quedar a cada lado del umbral")

  en3 <- paste(
    "Con `bei` y la pendiente del terreno (`bei.extra$grad`), calcula",
    sprintf("`rhohat` —que es aleatorio: pon `set.seed(%d)` justo antes— y", SEMILLA),
    "da el cociente entre su rho máximo y su rho mínimo.",
    "Después vuelve a calcularlo restringido al tramo entre los",
    "percentiles 5 y 95 de la pendiente OBSERVADA EN LOS ÁRBOLES. Los",
    "dos cocientes no se parecen. Explica cuál de los dos describe la",
    "relación y cuál describe la incertidumbre de estimarla donde no hay",
    "datos. Ajusta además `ppm(bei ~ grad, data = bei.extra)` y di si su z",
    "es coherente con alguno de los dos. Por último, reajusta la misma",
    "tendencia con `kppm(bei ~ grad, \"Thomas\", data = bei.extra)`, una vez",
    "con la corrección por defecto y otra con",
    "`statargs = list(correction = \"translate\")`, y di qué le pasa a la z.")
  E$e3 <- list(
    titulo = "La covariable que parecía mandar",
    enunciado = en3,
    pasos = list(
      list(paso = "Cociente rho máx/mín en todo el rango", valor = r10(razon_total)),
      list(paso = "Percentil 5 de la pendiente en los árboles", valor = r10(q[[1]])),
      list(paso = "Percentil 95 de la pendiente en los árboles", valor = r10(q[[2]])),
      list(paso = "Cociente rho máx/mín en el bulto", valor = r10(razon_bulto)),
      list(paso = "Cuántas veces infla la cola", valor = r10(razon_total / razon_bulto)),
      list(paso = "Árboles más empinados que el máximo de rho", valor = mas_empinados),
      list(paso = "Árboles menos empinados que el mínimo de rho", valor = menos_empinados),
      list(paso = "Coeficiente de la pendiente en ppm(bei ~ grad)", valor = r10(b_grad)),
      list(paso = "z de la pendiente en ppm(bei ~ grad)", valor = r10(z_grad)),
      list(paso = "Cociente que implica ppm entre los dos percentiles", valor = r10(raz_ppm)),
      list(paso = "z de la pendiente en kppm, corrección por defecto", valor = r10(kz_def$z)),
      list(paso = "z de la pendiente en kppm, corrección de traslación", valor = r10(kz_tra$z))),
    solucion = list(
      semilla = SEMILLA,
      razon_total = r10(razon_total), razon_bulto = r10(razon_bulto),
      cola_infla = r10(razon_total / razon_bulto),
      bulto = list(desde = r10(q[[1]]), hasta = r10(q[[2]])),
      n_arboles = npoints(bei),
      colas = list(x_max = r10(x_max), x_min = r10(x_min),
                   mas_empinados = mas_empinados, menos_empinados = menos_empinados),
      z_ppm = r10(z_grad),
      ppm = list(coef = r10(b_grad), ee = r10(ee_grad), razon_bulto = r10(raz_ppm)),
      kppm = list(defecto = lapply(kz_def, r10), isotropica = lapply(kz_iso, r10),
                  traslacion = lapply(kz_tra, r10)),
      z_critico = r10(z_crit),
      respuestas = list(
        responde(en3, paste(
          "Explica cuál de los dos describe la relación y cuál describe la",
          "incertidumbre de estimarla donde no hay datos"), paste(
          "El del bulto describe la relación: entre los dos percentiles están,",
          "por construcción, nueve de cada diez árboles, y ahí rho se estima con",
          "datos. El de todo el rango lo fijan las colas: su máximo cae donde no",
          "queda ningún árbol más empinado y su mínimo donde quedan unos pocos",
          "—los dos pasos de la tabla que los cuentan—, así que lo que mide es",
          "sobre todo lo mal que se estima rho donde casi no hay árboles.",
          # E-15 de la tercera revisión: la misma razón sale con dos valores
          sprintf("Si comparas el de todo el rango, %s, con el %s del módulo 7, no",
                  formatC(razon_total, format = "f", digits = 5),
                  formatC(D5_m7_grad, format = "f", digits = 5)),
          "es un error: es la misma curva con otro estado del generador —allí",
          "se calcula antes la elevación—, que es por lo que el enunciado fija",
          "la semilla justo antes.")),
        responde(en3, "di si su z es coherente con alguno de los dos", paste(
          "Con ninguno, porque no mide lo mismo: la z dice a cuántos errores",
          "estándar está el coeficiente de cero, no de qué tamaño es la relación.",
          "Lo que se puede poner al lado de un cociente es el cociente que el",
          "propio modelo implica entre los dos percentiles, y ese se queda del lado",
          "del bulto, lejos del de todo el rango.")),
        responde(en3, "di qué le pasa a la z", paste(
          "Se desploma. El coeficiente es el mismo, pero su error estándar, que",
          "ahora cuenta que los árboles vienen agrupados, se multiplica por unas",
          "diez, y la z pasa de abrumadora a quedarse en el umbral de 1.96: por",
          "debajo con la corrección por defecto y por encima con la de traslación.",
          "La z de `ppm` suponía árboles independientes. Es el mismo desplome que",
          "el módulo 11 mide en las sedes de Bogotá, y la misma dependencia de la",
          "corrección que enseña el ejercicio 5."))),
      lectura = paste(
        "Que el titular de una curva rhohat sea su cola pasa también en el caso",
        "canónico: no es una rareza del dato de nadie. La cola exagera cuánto",
        "manda la covariable, y la z de un `ppm` sobre un patrón agrupado",
        "exagera lo seguro que se puede estar de que manda.")))
  if (length(f <- sin_contestar(E$e3)))
    stop("E3: el enunciado pregunta y nadie contesta: ", paste(f, collapse = " | "))

  # -------------------------------------------------------------------
  # E4 · El modelo que ajusta y no se puede leer
  # -------------------------------------------------------------------
  message("  E4 · el modelo que ajusta y no se puede leer")
  # Un patrón canónico DESPLAZADO a coordenadas grandes: es lo que hace
  # un sistema de referencia con origen nacional, sin depender de Bogotá.
  DESPL <- 4.9e6
  # `spatstat.geom::` NO SOBRA: `data.table` —cargada arriba— exporta su
  # propio `shift()`, que enmascara al de spatstat y devuelve una lista.
  # El error salta después, dentro de `ppm`, diciendo que Q no es un
  # patrón puntual, sin mencionar `shift` ni `data.table` por ningún lado.
  sp_lejos <- spatstat.geom::shift(swedishpines, c(DESPL, DESPL))
  ee_de <- function(f) {
    vc <- suppressWarnings(try(vcov(f), silent = TRUE))
    if (is.null(vc) || inherits(vc, "try-error")) return(numeric(0))
    suppressWarnings(as.numeric(sqrt(diag(vc))))
  }
  f_lejos <- suppressWarnings(ppm(sp_lejos ~ x + y))
  f_cerca <- ppm(swedishpines ~ x + y)
  singular <- length(ee_de(f_lejos)) != length(coef(f_lejos))
  if (!singular) stop("E4: desplazar el patrón dejó de romper la información de Fisher")
  if (length(ee_de(f_cerca)) != length(coef(f_cerca)))
    stop("E4: el patrón sin desplazar también salió singular y el contraste se pierde")
  # «`vcov()` no falla: avisa y devuelve NULL», dice la respuesta. Se
  # comprueba tal cual, sin el `try` que lo taparía: si un día fallara,
  # la frase sería falsa.
  aviso_vc <- NA_character_
  vc_lejos <- withCallingHandlers(vcov(f_lejos), warning = function(w) {
    aviso_vc <<- conditionMessage(w); invokeRestart("muffleWarning") })
  if (!is.null(vc_lejos) || is.na(aviso_vc) || !grepl("singular", aviso_vc, fixed = TRUE) ||
      length(sqrt(diag(vc_lejos))) != 0L)
    stop("E4: vcov() ya no avisa y devuelve NULL, y la respuesta dice que sí")
  # Los coeficientes de pendiente SÍ coinciden: desplazar no cambia el
  # gradiente, solo el intercepto. Es lo que hace tan engañoso el caso.
  dif_pend <- max(abs(coef(f_lejos)[2:3] - coef(f_cerca)[2:3])) / max(abs(coef(f_cerca)[2:3]))
  if (dif_pend > 1e-6) stop("E4: desplazar el patrón ya mueve las pendientes")
  # «Todo el desplazamiento lo absorbe el intercepto»: b0' = b0 - D (bx + by).
  b0_esperado <- coef(f_cerca)[[1]] - DESPL * sum(coef(f_cerca)[2:3])
  if (abs(coef(f_lejos)[[1]] / b0_esperado - 1) > 1e-6)
    stop("E4: el intercepto desplazado ya no es el original menos el desplazamiento por las pendientes")

  en4 <- paste(
    "Toma `swedishpines` y desplázalo 4 900 000 unidades en x y en y,",
    "que es el orden de magnitud de unas coordenadas proyectadas con",
    "origen nacional. Ajusta `ppm(~ x + y)` al patrón original y al",
    "desplazado. Los dos ajustan y los dos devuelven coeficientes. Uno",
    "de los dos no devuelve errores estándar: encuentra cuál, di qué",
    "objeto de R vale `NULL` cuando eso pasa y por qué `try()` no lo",
    "caza. Compara además los coeficientes de x e y entre los dos",
    "ajustes y explica por qué se parecen tanto pese a todo.")
  E$e4 <- list(
    titulo = "El modelo que ajusta y no se puede leer",
    enunciado = en4,
    pasos = list(
      list(paso = "Desplazamiento aplicado", valor = DESPL),
      list(paso = "¿El ajuste desplazado da errores estándar?", valor = 0L),
      list(paso = "¿El ajuste original da errores estándar?", valor = 1L),
      list(paso = "Diferencia relativa entre las pendientes de los dos ajustes",
           valor = signif(dif_pend, 4)),
      list(paso = "Coeficiente de x del ajuste original", valor = r10(coef(f_cerca)[[2]])),
      list(paso = "Coeficiente de y del ajuste original", valor = r10(coef(f_cerca)[[3]])),
      list(paso = "Intercepto del ajuste original", valor = r10(coef(f_cerca)[[1]])),
      list(paso = "Intercepto del ajuste desplazado", valor = r10(coef(f_lejos)[[1]]))),
    solucion = list(
      desplazamiento = DESPL,
      coef_lejos = r10(unname(coef(f_lejos))), coef_cerca = r10(unname(coef(f_cerca))),
      ee_cerca = r10(ee_de(f_cerca)), ee_lejos_disponibles = 0L,
      dif_relativa_pendientes = signif(dif_pend, 4),
      respuestas = list(
        responde(en4, "encuentra cuál", paste(
          "El desplazado: el original da un error estándar por coeficiente y el",
          "desplazado, ninguno.")),
        responde(en4, "di qué objeto de R vale `NULL` cuando eso pasa y por qué `try()` no lo caza",
          paste(
          "`vcov()`. Por dentro sí hay un error: `solve()` no puede invertir la",
          "información de Fisher y la consola lo imprime, pero `vcov()` lo atrapa",
          "él mismo, avisa de que la matriz es singular y devuelve NULL; y",
          "`sqrt(diag(NULL))` devuelve una matriz 0 x 0 sin quejarse. Por eso un",
          "`try()` de fuera no ve nada: el error no llega al guion. Lo que delata el",
          "problema es que no haya un error estándar por coeficiente.")),
        responde(en4, paste(
          "Compara además los coeficientes de x e y entre los dos ajustes y",
          "explica por qué se parecen tanto pese a todo"), paste(
          "Son prácticamente los mismos —la diferencia relativa está en la tabla—",
          "porque desplazar el origen no cambia el gradiente: todo el",
          "desplazamiento lo absorbe el intercepto, que es lo único que cambia de",
          "un ajuste al otro. Lo que se rompe es la INVERSA de la información de",
          "Fisher, no el ajuste: con x e y del orden de millones, sus columnas",
          "son casi proporcionales a la del intercepto."))),
      lectura = paste(
        "Un ajuste que devuelve coeficientes no está leído todavía: antes de",
        "interpretar una z hay que comprobar que haya un error estándar por",
        "coeficiente. Y las coordenadas se centran antes de ajustar, como hace",
        "el módulo 9.")))
  if (length(f <- sin_contestar(E$e4)))
    stop("E4: el enunciado pregunta y nadie contesta: ", paste(f, collapse = " | "))

  # -------------------------------------------------------------------
  # E5 · Dos correcciones, dos respuestas
  # -------------------------------------------------------------------
  message("  E5 · dos correcciones, dos respuestas")
  k_iso <- ppp_kppm(redwood, "Thomas", "iso")
  k_tra <- ppp_kppm(redwood, "Thomas", PPP_CORR)
  dif <- function(a, b) r10(100 * abs(b - a) / abs(a))
  d_kappa <- dif(k_iso$parametros$kappa, k_tra$parametros$kappa)
  d_scale <- dif(k_iso$parametros$scale, k_tra$parametros$scale)
  d_mu    <- dif(k_iso$mu, k_tra$mu)
  if (max(d_kappa, d_scale, d_mu) < 5)
    stop("E5: las dos correcciones dejaron de divergir en redwood")

  en5 <- paste(
    "Ajusta un proceso de Thomas a `redwood` con `kppm`, dos veces: una",
    "pidiendo que K se estime con la corrección isotrópica y otra con la",
    "de traslación (`statargs = list(correction = ...)`). Da kappa, la",
    "escala y mu en los dos, y la diferencia relativa de cada uno.",
    "`redwood` vive en un cuadrado, así que aquí la isotrópica no cuesta",
    "nada: no hay ninguna razón de velocidad para preferir una. Contesta:",
    "¿cuál de los dos ajustes es el correcto, y qué dice tu respuesta",
    "sobre lo que el contraste mínimo está ajustando en realidad?")
  # La tabla daba kappa en los dos ajustes y de la escala y de mu solo la
  # diferencia, cuando el enunciado pide los seis valores: ahora van de
  # tres en tres, cada parámetro con su diferencia debajo.
  E$e5 <- list(
    titulo = "Dos correcciones, dos respuestas",
    enunciado = en5,
    pasos = list(
      list(paso = "kappa con isotrópica", valor = r10(k_iso$parametros$kappa)),
      list(paso = "kappa con traslación", valor = r10(k_tra$parametros$kappa)),
      list(paso = "Diferencia relativa en kappa (%)", valor = d_kappa),
      list(paso = "Escala con isotrópica", valor = r10(k_iso$parametros$scale)),
      list(paso = "Escala con traslación", valor = r10(k_tra$parametros$scale)),
      list(paso = "Diferencia relativa en la escala (%)", valor = d_scale),
      list(paso = "mu con isotrópica", valor = r10(k_iso$mu)),
      list(paso = "mu con traslación", valor = r10(k_tra$mu)),
      list(paso = "Diferencia relativa en mu (%)", valor = d_mu)),
    solucion = list(
      isotropica = list(kappa = r10(k_iso$parametros$kappa),
                        escala = r10(k_iso$parametros$scale), mu = r10(k_iso$mu)),
      traslacion = list(kappa = r10(k_tra$parametros$kappa),
                        escala = r10(k_tra$parametros$scale), mu = r10(k_tra$mu)),
      diferencias_pct = list(kappa = d_kappa, escala = d_scale, mu = d_mu),
      respuestas = list(
        responde(en5, paste(
          "¿cuál de los dos ajustes es el correcto, y qué dice tu respuesta",
          "sobre lo que el contraste mínimo está ajustando en realidad?"), paste(
          "Ninguno de los dos es «el» correcto: el contraste mínimo no ajusta el",
          "modelo al patrón, lo ajusta a una ESTIMACIÓN de K. Cambiar de",
          "estimador mueve los parámetros, y aquí los mueve sin que haya nada",
          "que ganar a cambio."))),
      lectura = paste(
        "Un ajuste de conglomerado sin decir con qué estimación de K se hizo",
        "está incompleto.")))
  if (length(f <- sin_contestar(E$e5)))
    stop("E5: el enunciado pregunta y nadie contesta: ", paste(f, collapse = " | "))

  E$meta <- list(capitulo = 5L, semilla = SEMILLA, n_ejercicios = 5L,
                 generado = format(Sys.Date()))

  txt5 <- jsonlite::toJSON(E, auto_unbox = TRUE, digits = 10, null = "null", na = "null")
  if (grepl('"NA"', txt5, fixed = TRUE))
    stop("cap5_soluciones.json: hay NA escritos como la cadena \"NA\"")
  writeLines(txt5, file.path(SALIDAS, "cap5_soluciones.json"), useBytes = TRUE)
  message(sprintf("  cap5_soluciones.json: %.1f KB",
                  file.size(file.path(SALIDAS, "cap5_soluciones.json")) / 1024))

  message(sprintf("  E1 · razones %.2f / %.2f / %.2f · %d selector(es) chocaron",
                  raz(s_jp), raz(s_rw), raz(s_sp), chocaron))
  message(sprintf("       chocó %s en %s: %.4f = tope; con tope %s devuelve %s; sin él, %.2f",
                  sel_ch, cual$patron, cual$sigma, TOPE_ANCHO, s_ancho, raz_sin))
  message(sprintf("  E2 · a sigma=2: defecto %+.2f %%, sin corregir %+.2f %%, Diggle %+.4f %%",
                  masas[[3]]$defecto_pct, masas[[3]]$sin_corregir_pct, masas[[3]]$diggle_pct))
  message(sprintf("  E3 · razon %.1f -> %.1f al quitar colas (infla %.1f) · z del ppm %.2f",
                  razon_total, razon_bulto, razon_total / razon_bulto, z_grad))
  message(sprintf("       ppm implica %.2f en el bulto · z de kppm %.3f (defecto) / %.3f (traslación)",
                  raz_ppm, kz_def$z, kz_tra$z))
  message(sprintf("  E4 · desplazado singular, original no; pendientes difieren %.2e",
                  dif_pend))
  message(sprintf("  E5 · kappa %+.1f %%, escala %+.1f %%, mu %+.1f %%",
                  d_kappa, d_scale, d_mu))
  invisible(E)
}

# =====================================================================
# CAPÍTULO 6 — «Datos de área y la matriz de pesos espaciales»
#
# LOS CINCO TRABAJAN SOBRE `nc`, NO SOBRE COLUMBUS NI SOBRE COLOMBIA.
# Misma regla que en el capítulo 5: los módulos ya enseñaron cada
# hallazgo sobre sus dos tableros, y repetirlo allí sería pedir que se
# recite. Un hallazgo que solo aparece donde te lo enseñaron es una
# anécdota; encontrarlo en otro mapa es lo que lo convierte en método.
# =====================================================================
solucion_cap6 <- function() {
  message("Capítulo 6 · los cinco ejercicios guiados")
  suppressPackageStartupMessages(library(spdep))
  set.seed(SEMILLA)
  E <- list()

  nc <- sf::st_read(system.file("shape/nc.shp", package = "sf"), quiet = TRUE)
  nc <- sf::st_transform(nc, 32617)
  cent <- suppressWarnings(sf::st_centroid(sf::st_geometry(nc)))
  xy <- sf::st_coordinates(cent)
  pares <- function(nb) {
    ij <- do.call(rbind, lapply(seq_along(nb), function(i) {
      j <- nb[[i]]; j <- j[j > 0]
      if (length(j) == 0) NULL else cbind(pmin(i, j), pmax(i, j))
    }))
    if (is.null(ij)) 0L else nrow(unique(ij))
  }

  message("  E1 · reina contra torre")
  reina <- poly2nb(nc, queen = TRUE)
  torre <- poly2nb(nc, queen = FALSE)
  E$e1 <- list(
    titulo = "La esquina que cambia el grado",
    enunciado = paste(
      "Sobre los 100 condados de <code>nc</code>, construye la contigüidad reina y la torre.",
      "Di cuántas parejas une cada una, cuántas hay SOLO en la reina y cuánto se mueve el grado",
      "medio. Después contesta: ¿puede la torre tener más vecinos que la reina en algún condado?",
      "Justifícalo con la definición, no con el dato."),
    pasos = list(
      list(paso = "Parejas por contigüidad reina", valor = pares(reina)),
      list(paso = "Parejas por contigüidad torre", valor = pares(torre)),
      list(paso = "Parejas que solo tiene la reina", valor = pares(reina) - pares(torre)),
      list(paso = "Grado medio con la reina", valor = r10(mean(card(reina)))),
      list(paso = "Grado medio con la torre", valor = r10(mean(card(torre)))),
      list(paso = "Condados cuyo grado cambia", valor = sum(card(reina) != card(torre)))),
    solucion = list(
      lectura = paste(
        "No puede. La torre exige compartir un TRAMO de frontera y la reina se conforma con un",
        "punto, así que toda pareja de la torre lo es también de la reina: la torre está",
        "contenida en la reina. La diferencia son los contactos de esquina, que sobre fronteras",
        "administrativas irregulares son pocos y sobre una retícula regular serían la mitad del",
        "grafo. El criterio importa lo que la geometría le deje importar.")))

  message("  E2 · k vecinos y la simetría")
  k4 <- knn2nb(knearneigh(cent, k = 4))
  asim <- sum(vapply(seq_along(k4), function(i)
    sum(vapply(k4[[i]], function(j) !(i %in% k4[[j]]), logical(1))), numeric(1)))
  sim4 <- make.sym.nb(k4)
  E$e2 <- list(
    titulo = "La reciprocidad rota",
    enunciado = paste(
      "Construye la vecindad de los 4 vecinos más próximos sobre <code>nc</code>. Comprueba si es",
      "simétrica y cuenta los pares (i, j) en los que j es vecino de i pero i no lo es de j.",
      "Simetrízala con <code>make.sym.nb</code> y di qué le pasa al grado. Después contesta:",
      "¿por qué la suma de la matriz W estandarizada por filas NO cambia al simetrizar?"),
    pasos = list(
      list(paso = "¿Es simétrica k = 4? (1 = sí)", valor = as.integer(is.symmetric.nb(k4))),
      list(paso = "Pares no recíprocos", valor = asim),
      list(paso = "Enlaces dirigidos con k = 4", valor = sum(card(k4))),
      list(paso = "Parejas distintas con k = 4", valor = pares(k4)),
      list(paso = "Grado medio tras simetrizar", valor = r10(mean(card(sim4)))),
      list(paso = "Grado máximo tras simetrizar", valor = max(card(sim4)))),
    solucion = list(
      lectura = paste(
        "Porque el estilo W divide cada fila por su propio grado, así que TODA fila suma 1 tenga",
        "los vecinos que tenga: la suma de la matriz vale n antes y después. Lo que cambia no es",
        "el total sino el reparto, y con él la influencia de cada vecino. Simetrizar compra la",
        "simetría al precio de perder lo que hacía atractivo al criterio: que el grado valiera k.")))

  message("  E3 · el umbral y los subgrafos")
  d1 <- max(unlist(nbdists(knn2nb(knearneigh(cent, k = 1)), cent)))
  nb_justo <- suppressWarnings(dnearneigh(cent, 0, d1))
  ds <- sort(unique(as.numeric(dist(xy))))
  ds <- ds[ds >= d1]
  lo <- 1L; hi <- length(ds)
  while (lo < hi) {
    mid <- (lo + hi) %/% 2L
    nbm <- suppressWarnings(dnearneigh(cent, 0, ds[mid]))
    if (n.comp.nb(nbm)$nc == 1L) hi <- mid else lo <- mid + 1L
  }
  d_conexo <- ds[lo]
  nb_conexo <- suppressWarnings(dnearneigh(cent, 0, d_conexo))
  E$e3 <- list(
    titulo = "El umbral que no conecta",
    enunciado = paste(
      "Calcula el umbral de distancia MÍNIMO que no deja ningún condado sin vecinos sobre",
      "<code>nc</code>. Comprueba cuántos subgrafos tiene el grafo en ese umbral. Después busca el",
      "umbral mínimo que además lo deja CONEXO, y di cuánto crece el grado medio entre los dos.",
      "Contesta: ¿por qué no basta con quitar las islas?"),
    pasos = list(
      list(paso = "Umbral mínimo sin islas (m)", valor = r10(d1)),
      list(paso = "Subgrafos en ese umbral", valor = n.comp.nb(nb_justo)$nc),
      list(paso = "Grado medio en ese umbral", valor = r10(mean(card(nb_justo)))),
      list(paso = "Umbral mínimo que conecta (m)", valor = r10(d_conexo)),
      list(paso = "Grado medio ahí", valor = r10(mean(card(nb_conexo)))),
      list(paso = "Cuánto crece el grado (veces)",
           valor = r10(mean(card(nb_conexo)) / mean(card(nb_justo))))),
    solucion = list(
      lectura = paste(
        "Porque no tener islas y ser conexo son propiedades distintas. Que nadie esté solo",
        "garantiza que toda unidad tiene con quién promediar; que el grafo sea conexo garantiza",
        "que la información puede viajar de cualquier unidad a cualquier otra, y es lo que casi",
        "siempre importa. Comprarla sube el umbral, y con él el grado medio: la vecindad se",
        "vuelve menos informativa justo cuando se vuelve utilizable.")))

  message("  E4 · los cinco estilos")
  y <- 1000 * nc$SID74 / nc$BIR74
  cors <- vapply(c("B", "W", "S", "C", "U"), function(e) {
    lw <- nb2listw(reina, style = e)
    r10(cor(y, lag.listw(lw, y)))
  }, numeric(1))
  E$e4 <- list(
    titulo = "El estilo que mueve la conclusión",
    enunciado = paste(
      "Sobre <code>nc</code>, calcula la tasa de muerte súbita infantil por mil nacimientos",
      "(<code>SID74 / BIR74</code>) y su rezago espacial bajo los cinco estilos de",
      "<code>nb2listw</code>. Da la correlación entre la tasa y su rezago en cada uno.",
      "Contesta: tres de los cinco dan EXACTAMENTE la misma correlación. ¿Cuáles y por qué?"),
    pasos = list(
      list(paso = "Correlación con el estilo B", valor = unname(cors["B"])),
      list(paso = "Correlación con el estilo W", valor = unname(cors["W"])),
      list(paso = "Correlación con el estilo S", valor = unname(cors["S"])),
      list(paso = "Correlación con el estilo C", valor = unname(cors["C"])),
      list(paso = "Correlación con el estilo U", valor = unname(cors["U"])),
      list(paso = "Estilos que coinciden con B",
           valor = sum(abs(cors - cors["B"]) < 1e-12))),
    solucion = list(
      lectura = paste(
        "B, C y U. Los tres son la MISMA matriz multiplicada por una constante —C por n dividido",
        "entre el total, U por uno entre el total— y una constante no mueve una correlación.",
        "Los que sí la cambian son W y S, que es exactamente lo que hacen: tratar a las filas de",
        "forma distinta según su grado. Elegir entre B, C y U es una decisión de escala; elegir",
        "entre esos y W o S es una decisión sobre qué significa el rezago.")))

  message("  E5 · el rezago contrae")
  lw <- nb2listw(reina, style = "W")
  wy <- lag.listw(lw, y)
  # LA MEDIA SIMPLE NO TIENE POR QUÉ CONSERVARSE (2026-10-02). La lectura decía «las medias coinciden porque
  # promediar no mueve el centro», y no es así: cada condado entra en el promedio de cada uno de sus vecinos, así que
  # en el rezago pesa lo que suma su columna de W, que no vale 1. Lo que W por filas conserva exactamente, con una
  # vecindad simétrica, es la media PONDERADA POR EL GRADO: Σ dᵢ (Wy)ᵢ = Σᵢ Σⱼ aᵢⱼ yⱼ = Σⱼ dⱼ yⱼ. Se publica en
  # los pasos para que se vea, y se comprueba aquí: si la vecindad dejara de ser simétrica, esto pararía.
  g5 <- card(reina)
  pond <- function(v) sum(g5 * v) / sum(g5)
  if (!is.symmetric.nb(reina) || abs(pond(wy) - pond(y)) > 1e-10)
    stop("E5: W por filas tendría que conservar la media ponderada por el grado, y no la conserva")
  E$e5 <- list(
    titulo = "La contracción del rezago",
    enunciado = paste(
      "Con la misma tasa del ejercicio anterior y la contigüidad reina estandarizada por filas,",
      "compara la distribución de la tasa con la de su rezago: media, desviación típica y",
      "correlación. Después contesta: si dibujas los dos mapas con la MISMA escala de color,",
      "¿cuál se verá más plano y por qué? ¿Es eso una propiedad del territorio?"),
    pasos = list(
      list(paso = "Media de la tasa", valor = r10(mean(y))),
      list(paso = "Media del rezago", valor = r10(mean(wy))),
      list(paso = "Media de la tasa ponderada por el grado", valor = r10(pond(y))),
      list(paso = "Media del rezago ponderada por el grado", valor = r10(pond(wy))),
      list(paso = "Desviación de la tasa", valor = r10(sd(y))),
      list(paso = "Desviación del rezago", valor = r10(sd(wy))),
      list(paso = "Contracción de la desviación (%)",
           valor = r10(100 * (1 - sd(wy) / sd(y)))),
      list(paso = "Correlación entre la tasa y su rezago", valor = r10(cor(y, wy)))),
    solucion = list(
      lectura = paste(
        "El del rezago, y no dice nada sobre Carolina del Norte: promediar contrae. La media de",
        "varios números queda entre el menor y el mayor de ellos, y el rezago es esa media hecha",
        "una vez por condado: ningún valor del rezago se sale del rango de la tasa, y la desviación",
        "cae mucho. Publicar los dos mapas con la misma escala sugiere que la variable «se suaviza»",
        "en el territorio cuando lo que se ha suavizado es la operación. Las medias simples se",
        "parecen, pero no por obligación: cada condado entra en el promedio de cada uno de sus",
        "vecinos, así que en el rezago no pesan todos igual. Lo que no se mueve nunca, con una",
        "vecindad simétrica como la reina, es la media ponderada por el grado, la que cuenta a cada",
        "condado tantas veces como vecinos tiene: es la misma en la tasa y en su rezago.")))

  E$meta <- list(capitulo = 6L, semilla = SEMILLA, n_ejercicios = 5L,
                 generado = format(Sys.Date()))

  txt6 <- jsonlite::toJSON(E, auto_unbox = TRUE, digits = 10, null = "null", na = "null")
  if (grepl('"NA"', txt6, fixed = TRUE))
    stop("cap6_soluciones.json: hay NA escritos como la cadena \"NA\"")
  writeLines(txt6, file.path(SALIDAS, "cap6_soluciones.json"), useBytes = TRUE)
  message(sprintf("  cap6_soluciones.json: %.1f KB",
                  file.size(file.path(SALIDAS, "cap6_soluciones.json")) / 1024))
  invisible(E)
}

# =====================================================================
# CAPÍTULO 7 — «Autocorrelación espacial global y local»
#
# LOS CINCO TRABAJAN SOBRE `nc`, NO SOBRE COLUMBUS NI SOBRE COLOMBIA.
# Misma regla que en el 5 y en el 6. Y la variable es la tasa de SIDS de
# 1979 por mil nacimientos, con la contigüidad reina: un dato real, con
# 100 condados, que el capítulo no ha mirado antes.
#
# El p y las réplicas son los del capítulo: el BILATERAL por rangos con
# 49 999 permutaciones, y Gi* con la unidad dentro de la permutación
# (auditoría de contenido del 2026-10-20; antes, el plegado con 24 999).
# Si el generador cambia ese convenio, esto tiene que cambiar con él, y por
# eso está escrito una sola vez. Las lecturas citan las cifras con
# sprintf y llevan guardas: si el dato deja de decir lo que la lectura
# dice, el generador se para.
# =====================================================================
solucion_cap7 <- function() {
  message("Capítulo 7 · los cinco ejercicios guiados")
  suppressPackageStartupMessages(library(spdep))
  set.seed(SEMILLA)
  E <- list()
  NSIM <- 49999L; P_COL <- "Pr(z != E(Ii)) Sim"; P_COLG <- "Pr(z != E(Gi)) Sim"
  P_PLEG <- "Pr(folded) Sim"; ALFA <- 0.05
  f4 <- function(x) formatC(as.numeric(x), format = "f", digits = 4)
  f3 <- function(x) formatC(as.numeric(x), format = "f", digits = 3)
  miles <- function(x) formatC(as.integer(x), format = "d", big.mark = " ")

  nc <- sf::st_read(system.file("shape/nc.shp", package = "sf"), quiet = TRUE)
  nc <- sf::st_transform(nc, 32617)
  y <- 1000 * nc$SID79 / nc$BIR79
  nb <- poly2nb(nc, queen = TRUE)
  lw <- nb2listw(nb, style = "W")
  z <- as.numeric(scale(y)); wz <- lag.listw(lw, z)

  message("  E1 · el índice a mano")
  mt <- moran.test(y, lw)
  mn <- moran.test(y, lw, randomisation = FALSE)
  set.seed(SEMILLA); mc <- moran.mc(y, lw, nsim = 999)
  E$e1 <- list(
    titulo = "El índice, pieza a pieza",
    enunciado = paste(
      "Sobre los 100 condados de <code>nc</code>, calcula la tasa de SIDS de 1979 por mil",
      "nacimientos (<code>1000 * SID79 / BIR79</code>) y su I de Moran con la contigüidad reina",
      "estandarizada por filas. Da E[I], la varianza por aleatorización y la z; luego el p por",
      "permutación con 999 réplicas. Después contesta: ¿por qué E[I] es negativa y no cero, y",
      "por qué el p por permutación no puede ser menor que 0.001?"),
    pasos = list(
      list(paso = "I de Moran", valor = r10(mt$estimate[1])),
      list(paso = "E[I] = -1/(n-1)", valor = r10(mt$estimate[2])),
      list(paso = "Varianza por aleatorización", valor = r10(mt$estimate[3])),
      list(paso = "z por aleatorización", valor = r10(mt$statistic)),
      list(paso = "z por normalidad", valor = r10(mn$statistic)),
      list(paso = "p por permutación (999 réplicas)", valor = r10(mc$p.value)),
      # Una cifra que sale de simular lleva su error: con 999 réplicas el p
      # tiembla en la tercera cifra (de 0.005 a 0.020 con otras semillas).
      list(paso = "Error de Monte Carlo de ese p", valor = r10(sqrt(mc$p.value * (1 - mc$p.value) / 999)))),
    solucion = list(
      lectura = paste(
        "E[I] es -1/(n-1) porque z'Wz suma productos de pares DISTINTOS: bajo la hipótesis nula",
        "cada z_i z_j con i distinto de j tiene esperanza -1/(n-1) —los valores están tipificados",
        "y suman cero, así que un valor alto obliga a los demás a compensar—, y ese sesgo se",
        "desvanece con n pero nunca es cero. El p por permutación cuenta cuántas de las 999",
        "réplicas igualan o superan la I observada y suma uno por la propia observación: el",
        "menor valor posible es 1/(999 + 1). Este p no está en ese suelo, así que lo que limita",
        sprintf("aquí no es el suelo sino el azar de las réplicas: su error de Monte Carlo, %s,", f3(sqrt(mc$p.value * (1 - mc$p.value) / 999))),
        "dice que otra semilla daría otra tercera cifra. Para afinarlo hacen falta más réplicas,",
        "no más decimales.")))
  if (mc$p.value <= 2 / 1000) stop("E1: el p está en el suelo y la lectura dice que no")

  message("  E2 · la pendiente es I, salvo cuando no")
  pend_W <- unname(coef(lm(wz ~ z))[2])
  lwB <- nb2listw(nb, style = "B")
  wzB <- lag.listw(lwB, z)
  pend_B <- unname(coef(lm(wzB ~ z))[2])
  I_B <- moran.test(y, lwB)$estimate[1]
  cuad <- ifelse(z >= 0, ifelse(wz >= 0, "AA", "AB"), ifelse(wz >= 0, "BA", "BB"))
  E$e2 <- list(
    titulo = "La recta del diagrama",
    enunciado = paste(
      "Tipifica la tasa (z) y calcula su rezago Wz con la W estandarizada por filas. Ajusta la",
      "recta de Wz sobre z y compara la pendiente con la I de Moran. Cuenta los condados en cada",
      "cuadrante. Repite la recta con la W BINARIA (estilo B) y compara otra vez con la I bajo",
      "ese estilo. Después contesta: ¿por qué la pendiente coincide con I en un caso y no en el",
      "otro?"),
    pasos = list(
      list(paso = "Pendiente de Wz sobre z (estilo W)", valor = r10(pend_W)),
      list(paso = "I de Moran (estilo W)", valor = r10(mt$estimate[1])),
      list(paso = "Condados alto-alto", valor = sum(cuad == "AA")),
      list(paso = "Condados bajo-bajo", valor = sum(cuad == "BB")),
      list(paso = "Condados alto-bajo", valor = sum(cuad == "AB")),
      list(paso = "Condados bajo-alto", valor = sum(cuad == "BA")),
      list(paso = "Pendiente con la W binaria (estilo B)", valor = r10(pend_B)),
      list(paso = "I de Moran con la W binaria", valor = r10(I_B))),
    solucion = list(
      lectura = paste(
        "I = (n/S0) · z'Wz / z'z y la pendiente de mínimos cuadrados de Wz sobre z es z'Wz / z'z,",
        "así que las dos coinciden exactamente cuando n/S0 = 1, es decir, cuando W está",
        "estandarizada por filas y cada fila suma uno. Con la W binaria S0 es el número de",
        "enlaces, n/S0 ya no vale uno y la pendiente se separa de I por ese factor. El diagrama",
        "de Moran es una lectura de I, no una definición: solo lo es bajo el estilo W.")))

  message("  E3 · Geary contra Moran")
  gt <- geary.test(y, lw)
  i_max <- which.max(y)
  y2 <- y; y2[i_max] <- y2[i_max] * 3
  I3 <- moran.test(y2, lw)$estimate[1]; c3 <- geary.test(y2, lw)$estimate[1]
  # EL LÍMITE DE c NO ES 1: con el valor de k sin tope, c tiende a
  # (1 + suma de la columna k de W)/2, que depende de la vecindad de k
  # (auditoría de contenido del 2026-10-20; la lectura anterior decía que
  # tendía a 1 y que «se quedaba donde estaba», y con el factor 3 se ALEJA).
  c_lim <- (1 + colSums(listw2mat(lw))[i_max]) / 2
  if (abs(c3 - 1) <= abs(gt$estimate[1] - 1)) stop("E3: c ya no se aleja de 1 con el factor 3")
  if (abs(I3 - mt$estimate[1]) <= abs(c3 - gt$estimate[1])) stop("E3: I ya no se mueve más que c")
  E$e3 <- list(
    titulo = "El condado disparado",
    enunciado = paste(
      "Calcula la c de Geary de la tasa con la misma W, su z y 1 - c, y compáralo con I.",
      "Después localiza el condado de mayor tasa, multiplícala por tres y recalcula I y c.",
      "Contesta: ¿cuál de los dos índices se movió más, y qué mide cada uno para que pase eso?"),
    pasos = list(
      list(paso = "c de Geary", valor = r10(gt$estimate[1])),
      list(paso = "z de Geary", valor = r10(gt$statistic)),
      list(paso = "1 - c", valor = r10(1 - gt$estimate[1])),
      list(paso = "I de Moran", valor = r10(mt$estimate[1])),
      list(paso = "I con el condado disparado", valor = r10(I3)),
      list(paso = "c con el condado disparado", valor = r10(c3)),
      list(paso = "Límite de c si el valor creciera sin tope", valor = r10(c_lim))),
    solucion = list(
      lectura = paste(
        sprintf("El que se movió fue I: cayó de %s a %s, casi a la mitad, mientras c apenas pasó de",
                f4(mt$estimate[1]), f4(I3)),
        sprintf("%s a %s, y además se ALEJÓ de 1. En Moran, el producto del condado disparado con",
                f4(gt$estimate[1]), f4(c3)),
        "sus vecinos crece como el valor, pero el denominador crece como su cuadrado, así que I",
        "se hunde hacia su valor nulo. En Geary, las diferencias al cuadrado con los vecinos y",
        "la varianza crecen las dos como el cuadrado, así que el cociente no se hunde: tiende a",
        sprintf("un límite que solo depende de la vecindad del condado, (1 + la suma de su columna de W)/2 = %s", f4(c_lim)),
        sprintf("para %s, y no a 1. Con el factor 3 todavía está bajando antes de subir hacia", nc$NAME[i_max]),
        "ese límite. Ninguno de los dos es robusto, pero se mueven distinto, y por eso una",
        "discrepancia entre 1 - c e I puede venir de un atípico. No es la única causa posible:",
        "los dos índices miden cosas distintas, y el diagrama de Moran es donde se mira cuál de",
        "las dos es.")))

  message("  E4 · el mapa LISA que miente")
  lmp <- localmoran_perm(y, lw, nsim = NSIM, iseed = SEMILLA, no_repeat_in_row = TRUE)
  lmp999 <- localmoran_perm(y, lw, nsim = 999L, iseed = SEMILLA, no_repeat_in_row = TRUE)
  p <- lmp[, P_COL]; p999 <- lmp999[, P_COL]; pleg <- lmp[, P_PLEG]
  q <- as.character(attr(lmp, "quadr")$mean)
  sig <- p < ALFA
  # Réplicas mínimas: el p bilateral no baja de 2/(nsim+1) y Bonferroni
  # pide p < alfa/n ESTRICTO, así que nsim + 1 > 2n/alfa; con n = 100,
  # 4 000 (la versión anterior, con el plegado y ceiling(n/alfa) - 1,
  # daba 1 999 y se quedaba una corta). En aritmética entera: 2n/alfa = 40n.
  nsim_min4 <- as.integer(round(2 * 100 / ALFA))
  n_bonf <- sum(p.adjust(p, "bonferroni") < ALFA); n_fdr <- sum(p.adjust(p, "fdr") < ALFA)
  # La lectura cuenta esto: con réplicas de sobra el mapa corregido sale
  # vacío IGUAL, porque el p mínimo queda lejos del umbral. Si cambia, para.
  if (n_bonf != 0L || n_fdr != 0L || min(p) < ALFA / 100)
    stop("E4: algún condado sobrevive a la corrección y la lectura dice que ninguno")
  if (sum(pleg < ALFA) <= sum(sig)) stop("E4: el plegado ya no marca más que el bilateral")
  E$e4 <- list(
    titulo = "El mapa que sale por defecto",
    enunciado = paste(
      "Calcula los I locales de la tasa con <code>localmoran_perm</code>, primero con 999",
      "réplicas y luego con 49 999, y usa el p bilateral por rangos",
      "(<code>Pr(z != E(Ii)) Sim</code>). Cuenta los condados significativos al 5 % sin",
      "corregir —y cuántos de ellos son alto-alto y bajo-bajo—, con Bonferroni y con FDR;",
      "cuenta también cuántos marcaría sin corregir el p plegado de GeoDa",
      "(<code>Pr(folded) Sim</code>), y da el número mínimo de réplicas para que Bonferroni",
      "sea alcanzable con n = 100. Después contesta: ¿por qué el mapa corregido sale vacío con",
      "999 réplicas, y por qué sale vacío también con 49 999?"),
    pasos = list(
      list(paso = "Significativos al 5 % sin corregir (49 999)", valor = sum(sig)),
      list(paso = "Los mismos con el p plegado", valor = sum(pleg < ALFA)),
      list(paso = "Significativos con Bonferroni (49 999)", valor = n_bonf),
      list(paso = "Significativos con FDR (49 999)", valor = n_fdr),
      list(paso = "p mínimo (49 999)", valor = r10(min(p))),
      list(paso = "Réplicas mínimas para Bonferroni con n = 100", valor = nsim_min4),
      list(paso = "Alto-alto sin corregir", valor = sum(sig & q == "High-High")),
      list(paso = "Bajo-bajo sin corregir", valor = sum(sig & q == "Low-Low")),
      list(paso = "Significativos con Bonferroni (999)", valor = sum(p.adjust(p999, "bonferroni") < ALFA))),
    solucion = list(
      lectura = paste(
        "Con 999 réplicas el p bilateral no baja de 2/1 000 = 0.002 y Bonferroni pide p <",
        "0.05/100 = 0.0005: ningún condado puede sobrevivir, sea cual sea el dato. Hacen falta",
        sprintf("al menos %s réplicas para que UNO pueda. Con 49 999 el suelo baja a 0.00004 y ya", miles(nsim_min4)),
        sprintf("podría, y aun así el mapa corregido sale vacío: el p más pequeño es %s, lejos del", f4(min(p))),
        "umbral. Este mapa no está vacío por el procedimiento, sino porque ningún conglomerado",
        "local resiste la corrección, aunque el I global sí sea significativo. Sin corregir, cien",
        sprintf("tests al 5 %% esperan unos cinco falsos positivos aunque no haya nada, y aquí salen %d;", sum(sig)),
        sprintf("con el p plegado de GeoDa salen %d, porque ese p es de una cola y al 5 %% marca", sum(pleg < ALFA)),
        "cerca del doble. FDR está en medio: controla la proporción de falsos entre los que",
        "declara, no la probabilidad de declarar alguno.")))

  message("  E5 · Gi* no es LISA")
  gs <- localG_perm(y, nb2listw(include.self(nb), style = "W"), nsim = NSIM, iseed = SEMILLA,
                    no_repeat_in_row = TRUE, fix_i_in_Gstar_permutations = FALSE)
  gz <- as.numeric(gs); gp <- attr(gs, "internals")[, P_COLG]
  caliente <- gp < ALFA & gz > 0; frio <- gp < ALFA & gz < 0
  atipico <- sig & q %in% c("High-Low", "Low-High")
  # Lo que la lectura cuenta de los atípicos, comprobado: ninguno llega al
  # 5 % en Gi*, pero los dos tienen la z del signo de su vecindad, el
  # contrario al suyo; y el alto-bajo es «alto» por muy poco.
  ia <- which(atipico)
  signo_vecindad <- (q[ia] == "High-Low" & gz[ia] < 0) | (q[ia] == "Low-High" & gz[ia] > 0)
  if (length(ia) != 2L || any(caliente[ia] | frio[ia]) || !all(signo_vecindad))
    stop("E5: los atípicos ya no son dos, o Gi* los marca al 5 %, o su z no lleva el signo de su vecindad")
  i_ab <- ia[q[ia] == "High-Low"]; i_ba <- ia[q[ia] == "Low-High"]
  E$e5 <- list(
    titulo = "Intensidad, no similitud",
    enunciado = paste(
      "Calcula la Gi* de Getis-Ord de la tasa (con el condado incluido entre sus propios",
      "vecinos y dentro de la permutación —<code>fix_i_in_Gstar_permutations = FALSE</code>—,",
      "W estandarizada por filas, 49 999 réplicas y el p bilateral) y cuenta los puntos",
      "calientes y fríos al 5 %. Cruza con el LISA del ejercicio anterior: ¿cuántos condados",
      "son atípicos espaciales (alto-bajo o bajo-alto) significativos para LISA, y cuántos de",
      "ellos marca Gi*? Mira también el signo de su z. Después contesta: ¿por qué Gi* no tiene",
      "una categoría para un atípico, y de qué color tiende a pintarlo?"),
    pasos = list(
      list(paso = "Puntos calientes al 5 %", valor = sum(caliente)),
      list(paso = "Puntos fríos al 5 %", valor = sum(frio)),
      list(paso = "Atípicos espaciales significativos (LISA)", valor = sum(atipico)),
      list(paso = "Atípicos que Gi* declara calientes o fríos al 5 %", valor = sum(atipico & (caliente | frio))),
      list(paso = sprintf("z de Gi* del alto-bajo (%s)", nc$NAME[i_ab]), valor = r10(gz[i_ab])),
      list(paso = sprintf("z de Gi* del bajo-alto (%s)", nc$NAME[i_ba]), valor = r10(gz[i_ba])),
      list(paso = "Gi* máxima (z)", valor = r10(max(gz))),
      list(paso = "Condados alto-alto que Gi* llama calientes", valor = sum(sig & q == "High-High" & caliente))),
    solucion = list(
      lectura = paste(
        "Gi* suma los valores de la vecindad —el condado incluido— y la compara con lo que",
        "sumaría una vecindad cualquiera: mide INTENSIDAD, si la zona es alta o baja en",
        "conjunto. LISA multiplica la desviación del condado por la de sus vecinos: mide",
        "SIMILITUD, si se parece a lo que le rodea. Por eso Gi* no tiene una categoría para",
        "«distinto de lo que le rodea». Aquí ninguno de los dos atípicos llega al 5 % en Gi*,",
        "pero su z lleva el signo de su vecindad, el contrario al suyo:",
        sprintf("%s, alto entre bajos, tiene z = %s; %s, bajo entre altos, z = %s. Con un nivel",
                nc$NAME[i_ab], f3(gz[i_ab]), nc$NAME[i_ba], f3(gz[i_ba])),
        "más laxo, el primero saldría FRÍO y el segundo CALIENTE: del color de sus vecinos. Y",
        sprintf("%s es «alto» por muy poco —su valor tipificado es %s—: es la lección del módulo 9,",
                nc$NAME[i_ab], f3(z[i_ab])),
        "alto y bajo son el signo, y un valor casi medio decide su cuadrante por unas centésimas. No",
        "es que uno acierte y el otro no: contestan preguntas distintas.")))

  E$meta <- list(capitulo = 7L, semilla = SEMILLA, n_ejercicios = 5L,
                 nsim = NSIM, p = P_COL, generado = format(Sys.Date()))

  txt7 <- jsonlite::toJSON(E, auto_unbox = TRUE, digits = 10, null = "null", na = "null")
  if (grepl('"NA"', txt7, fixed = TRUE))
    stop("cap7_soluciones.json: hay NA escritos como la cadena \"NA\"")
  writeLines(txt7, file.path(SALIDAS, "cap7_soluciones.json"), useBytes = TRUE)
  message(sprintf("  cap7_soluciones.json: %.1f KB",
                  file.size(file.path(SALIDAS, "cap7_soluciones.json")) / 1024))
  invisible(E)
}

# =====================================================================
for (cap in CAPS) {
  fn <- get0(paste0("solucion_cap", cap))
  if (is.null(fn)) stop(sprintf("no hay soluciones para el capítulo %d todavía", cap))
  fn()
}
