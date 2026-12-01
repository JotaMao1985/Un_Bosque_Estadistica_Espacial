#!/usr/bin/env python3
"""
prueba_ensambla_cap1.py — le rompe las guardas de compilación al ensamblador
y exige que las cace

Material de Estadística Espacial 2026-II (20929). T1.3.n.

POR QUÉ EXISTE. `ensambla_cap1.py` tiene **41 guardas de compilación** que no
comprueba nadie. Nacieron de defectos reales —el mapa desplazado de T1.2, la
serie recortada de T1.4, el variograma ajeno de T1.3— y cada tarea las probó
con un guion de sesión que se perdió al cerrarla. Un `MAL` que nadie ha visto
salir puede estar bien escrito o puede ser incapaz de dispararse, y desde
fuera se ven igual: es la lección de T0.5, y este proyecto ya la pagó dos
veces.

LO QUE LAS HACE DISTINTAS DEL AUDITOR. `audita_cap1.py` mira **archivos**;
estas guardas miran **el hueco entre archivos**, y entre el dato y el
cableado que lo dibuja. Por eso no bastan las tres familias del arnés del
auditor: hay que poder envenenar tres superficies distintas.

  · **los JSON** — cuando la guarda vigila el dato o la coherencia entre dos
    archivos que R escribe por separado;
  · **el propio ensamblador**, parcheado EN COPIA — cuando vigila sus propios
    literales (cuántos módulos, los tipos de pregunta del quiz, el tope del
    deslizador). Y es el modelo de amenaza correcto: esas guardas existen
    justo para el día en que alguien edite el ensamblador.
  · **la plantilla**, también en copia — cuando la guarda cuenta un ancla
    suya. Lo que sigue explica por qué esa vía existe y las otras de la
    plantilla no.

LA PLANTILLA SE ENVENENA, PERO SOLO POR UN LADO. Esta cabecera decía lo
contrario —«no es alcanzable», sin matiz— hasta que T2.2b entró justamente por
ahí. La distinción es entre lo que la guarda cuenta y CUÁNDO lo cuenta:

  · **Sus ANCLAS sí son alcanzables.** Las guardas de `reemplaza_region` y
    `sustituye` cuentan el ancla en el documento EN CURSO, antes de haber
    sustituido nada, así que un ancla duplicada en la plantilla —un
    `const courseData = {` de más, un segundo registro de
    `GEOMAPAS['demo-mapa']`— llega entera y para el ensamblado en seco. Dos de
    las seis inyecciones de T2.2b entran por esta puerta.
  · **Su CONTENIDO sustituido no lo es.** Se midió. El ensamblador sustituye
    los cinco módulos de demostración de la plantilla por los doce del
    capítulo, así que ni sus `<template>` ni sus siete lienzos llegan al
    marcado que las guardas cuentan: quitarle un `</template>` o un
    `aria-label` deja el ensamblado *limpio*. Ése sigue siendo un hueco de las
    guardas, no del arnés, y conviene tenerlo presente en T3.1 y T4.1, que
    **sí** tocan la plantilla y la retropropagan a los tres capítulos. Quien
    quiera cerrarlo tendrá que añadir una guarda que mire la plantilla ANTES
    de sustituirla; el día que exista, este arnés la inventariará solo.

NADA DE ESTO TOCA LO PUBLICADO. Las cinco variables de entorno de
`ensambla_cap1.py` —`CAP1_DATOS`, `CAP1_MAPAS`, `CAP1_SOLUCIONES`,
`CAP1_PLANTILLA` y `CAP1_DESTINO`— redirigen entradas y salida a un
directorio temporal. Importa que la SALIDA también se redirija: el
ensamblador escribe el HTML **antes** de correr sus guardas, así que un arnés
que solo redirigiera la entrada dejaría el capítulo publicado construido con
datos rotos en cada inyección. Al final se verifica byte a byte.

LAS DOS REGLAS DEL ARNÉS, heredadas de `prueba_auditor_cap1.py`:

  1. **Cada tanda empieza y acaba con un CONTROL sin inyectar nada.** Si el
     ensamblador no sale limpio sobre el original, cualquier «acierto»
     posterior es falso.
  2. **«N de N» no basta.** Se cuenta también **cuántas guardas se han visto
     disparar**, y se imprime la lista de las que no. Una guarda que nunca ha
     fallado puede estar bien escrita o puede ser inalcanzable, y desde fuera
     se ven igual.

Y dos más, propias, que costaron sendos errores míos el día que se escribió:

  3. **Una inyección que no cambia nada no es una inyección.** Toda sustitución
     comprueba que de verdad modificó el archivo y, si no, se informa como
     `INERTE` —avería DEL ARNÉS— y no como guarda que se coló. Sin esto, una
     guarda intacta y un literal que cambió de sitio se ven exactamente igual.
     El tipo `falta`, que inyecta AUSENCIA, hace la misma comprobación del
     revés: no «¿cambió el archivo?» sino «¿de verdad no está?».

  4. **La cobertura se MIDE, no se deduce del mensaje.** La primera versión
     emparejaba el texto del `MAL` con el trozo literal más largo de cada
     `problemas.append`, y dijo «sin ver disparar» de una guarda que acababa de
     dispararse: la inyección que la prueba reescribe el marcador que su
     mensaje nombra. Ahora se traza la ejecución con `sys.settrace` y cada
     guarda se identifica por su **ordinal** —no por su línea, que una
     sustitución de texto desplaza en la copia—. Un arnés cuya cobertura se
     equivoca es peor que uno sin cobertura: invita a añadir inyecciones que
     sobran y a dar por cubierto lo que no lo está.

Uso:  python3 precalculo/prueba_ensambla_cap1.py
Devuelve 1 si algún defecto se cuela o si alguna inyección resulta inerte.
"""
from __future__ import annotations

import ast
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
PRECALCULO = RAIZ / "precalculo"
SALIDAS = PRECALCULO / "salidas"
ENSAMBLADOR = PRECALCULO / "ensambla_cap1.py"
PLANTILLA = RAIZ / "plantilla" / "plantilla-capitulo.html"
PUBLICADO = RAIZ / "Htmls_Espacial" / "capitulo-1-datos-espaciales.html"

# superficie -> (variable de entorno, archivo de origen)
SUPERFICIES = {
    "datos":       ("CAP1_DATOS", SALIDAS / "cap1_datos.json"),
    "mapas":       ("CAP1_MAPAS", SALIDAS / "cap1_mapas.json"),
    "soluciones":  ("CAP1_SOLUCIONES", SALIDAS / "cap1_soluciones.json"),
    # Se copia, se redirige y SÍ se envenena, pero solo por sus anclas: lo
    # que el ensamblador sustituye no llega al marcado. Ver la cabecera.
    "plantilla":   ("CAP1_PLANTILLA", PLANTILLA),
    "ensamblador": (None, ENSAMBLADOR),      # se parchea la copia y se ejecuta
}


# =====================================================================
# El inventario de guardas, leído del código y no de una lista a mano
#
# A mano se queda desactualizado en la primera tarea que añada una guarda
# —y esa es justo la tarea que más necesita saber si la ha probado—. Con
# `ast` la cuenta la lleva el propio archivo.
# =====================================================================
def inventario(ruta: pathlib.Path = ENSAMBLADOR) -> list[tuple[int, str]]:
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    guardas = []

    def firma_de(arg) -> str:
        # El trozo literal más largo del mensaje: lo único que sobrevive a
        # las llaves de la f-string y sirve para reconocerlo por pantalla.
        lits = [n.value for n in ast.walk(arg)
                if isinstance(n, ast.Constant) and isinstance(n.value, str)]
        return max(lits, key=len).strip() if lits else ""

    for nodo in ast.walk(arbol):
        if not (isinstance(nodo, ast.Call) and nodo.args):
            continue
        f = nodo.func
        acumula = (isinstance(f, ast.Attribute) and f.attr == "append"
                   and isinstance(f.value, ast.Name) and f.value.id == "problemas")
        # Los PAROS DUROS también son guardas, y hasta T2.2 no se contaban.
        # El ensamblador para con `sys.exit("PARADO: …")` cuando no puede
        # seguir —una ancla que no aparece, la fila de phi = 4 que falta—, y
        # esas siete quedaban fuera del inventario: ni se medía su cobertura
        # ni una nueva aparecía sola en «sin ver disparar», que es
        # justamente lo que el criterio transversal de T1.3.n promete. Se
        # exige que el argumento sea texto para dejar fuera el
        # `sys.exit(main())` del final, que no es una guarda.
        para = (isinstance(f, ast.Attribute) and f.attr == "exit"
                and isinstance(f.value, ast.Name) and f.value.id == "sys"
                and isinstance(nodo.args[0], (ast.Constant, ast.JoinedStr))
                and firma_de(nodo.args[0]))
        if acumula or para:
            guardas.append((nodo.lineno, firma_de(nodo.args[0])))
    return sorted(guardas)


# =====================================================================
# Los defectos
#
# Tres formas. Dos vienen del arnés del auditor —mutar el objeto ya parseado
# (los tres JSON) o sustituir texto (el ensamblador, la plantilla)— y las dos
# escriben un archivo ROTO. La tercera, `falta`, hace lo contrario: deja la
# ruta apuntando a un archivo que NO EXISTE, que es la única manera de llegar
# a la guarda que se dispara antes de que haya nada que leer. (T2.2b)
# =====================================================================
# nombre de la inyección -> trozo del mensaje de la guarda que TIENE que
# dispararse. Las guardas de `guardas_de_t22()` no son `problemas.append` y
# el inventario de arriba no las cuenta: para ellas no basta con que el
# ensamblado pare, tiene que parar diciendo ESO. Sin esto, una inyección
# que cazaba otra guarda anterior daba por probada una que nunca se disparó
# (verificación de R2 · T2.2: tres casos).
ESPERA: dict[str, str] = {}


def defectos() -> list[tuple[str, str, str, object]]:
    """(nombre, superficie, tipo, acción). tipo ∈ {'obj', 'txt', 'falta'}."""
    D: list[tuple[str, str, str, object]] = []

    def obj(nombre, superficie, f):
        D.append((nombre, superficie, "obj", f))

    def falta(nombre, superficie):
        """La superficie se redirige a un temporal que no se crea.

        No lleva acción: lo que inyecta es la AUSENCIA del archivo, y quien
        comprueba que de verdad falta es el bucle de `main()`.
        """
        D.append((nombre, superficie, "falta", None))

    def txt(nombre, superficie, *pares, veces=1):
        """`pares` son (viejo, nuevo) sueltos o varios seguidos.

        `veces=0` sustituye TODAS las apariciones: hace falta para las guardas
        que cuentan, donde cambiar una sola no mueve el contador. Y varios
        pares hacen falta cuando el mismo marcador vive escapado y crudo en
        sitios distintos del ensamblador.
        """
        it = iter(pares)
        D.append((nombre, superficie, "txt",
                  [(v, n, veces) for v, n in zip(it, it)]))

    # --- Estructura del documento (superficie: el ensamblador) ----------
    txt("los doce módulos dejan de ser doce", "ensamblador",
        '<template id="module-{num}">', '<template id="modulos-{num}">')
    txt("los ejercicios guiados dejan de ser ocho", "ensamblador",
        '<div class="ejercicio-guiado">', '<div class="ejercicio-guiada">')
    txt("las dos autoevaluaciones se quedan en una", "ensamblador",
        'data-quiz="cap1-diagnostica"', 'data-quiz="cap1"')
    txt("un lienzo se queda sin aria-label", "ensamblador",
        'aria-label="Variograma de una realización frente al teórico promediado en cada clase de distancia, con la banda '
        'del 5 al 95 por ciento sobre mil realizaciones" role="img"', 'role="img"')
    txt("una plantilla abre y no cierra", "ensamblador",
        "</template>\n", "\n")
    txt("un tipo de pregunta que el motor no conoce", "ensamblador",
        "tipo: 'grafico'", "tipo: 'diagrama'")
    txt("un .geomapa usado sin registrar", "ensamblador",
        'data-geomapa="cap1-realizacion"', 'data-geomapa="cap1-inventado"')
    # Cuenta apariciones, así que hay que quitarlas todas: con una menos el
    # contador sigue muy por encima del umbral y la guarda no se entera.
    # Esta hay que hacerla con cuidado, y el primer intento salió mal: el
    # marcador que la guarda cuenta es el MISMO literal que ella usa para
    # contarlo, así que un `replace` global reescribía la propia línea
    # `cifras = doc.count(...)` y el contador pasaba a contar otra cosa —97
    # en vez de 28, y verde—. Se aparta la línea de la guarda, se vacían los
    # marcadores del contenido y se devuelve la guarda intacta. Una inyección
    # que modifica la comprobación que quiere probar no prueba nada.
    txt("los bloques de código pierden sus líneas de salida esperada", "ensamblador",
        'cifras = doc.count("#&gt;") + doc.count("#>")',
        'cifras = doc.count("@@ESC@@") + doc.count("@@CRU@@")',
        "#&gt;", "#  ",
        "#>", "# ",
        '@@ESC@@', '#&gt;',
        '@@CRU@@', '#>',
        veces=0)
    txt("un espacio fino se cuela dentro de una fórmula", "ensamblador",
        "\\\\(\\\\phi = {ur['phi']}\\\\)", "\\\\(\\\\phi = 4\\u202f000\\\\)")
    txt("un espacio fino de LaTeX se cuela en la prosa", "ensamblador",
        "{ent(ne['enes'][0])} a {ent(ne['enes'][-1])} observaciones",
        "{ent_mate(ne['enes'][0])} a {ent_mate(ne['enes'][-1])} observaciones")

    # --- Módulo 5: el deslizador de rho (T1.1) --------------------------
    txt("el tope del deslizador deja de ser legible", "ensamblador",
        "const RHO_MAX = 0.3;", "const RHO_TOPE = 0.3;")
    txt("el deslizador ya no alcanza el ancla de rho = 0.1", "ensamblador",
        "const RHO_MAX = 0.3;", "const RHO_MAX = 0.05;")
    obj("un ancla de rho se mueve bajo los pies de la prosa", "datos",
        lambda o: o["n_efectivo"]["rhos"].__setitem__(1, 0.011))
    obj("el tope del deslizador deja de estar en la rejilla", "datos",
        lambda o: o["n_efectivo"]["rhos"].__setitem__(6, 0.31))
    obj("enes y rejilla del módulo 5 se desordenan", "datos",
        lambda o: o["n_efectivo"]["enes"].__setitem__(-1, 999))
    obj("el rombo de Colombia se sube por encima de la diagonal", "datos",
        lambda o: o["n_efectivo"].__setitem__("desercion_municipal", 2000.0))

    # --- Módulo 5: lo que su prosa afirma (R1) ---------------------------
    #
    # Una inyección por guarda. Lo que se ataca no son cifras sueltas —eso es
    # de los auditores— sino las FRASES que las unen: «pasa por el rombo», «son
    # el mismo número», «el mismo número en todas», «más que el valor que
    # busca», «no sube». Y que el rho «medido» por bandas, retirado en esta
    # ronda, no pueda volver al JSON sin que el ensamblador pare.
    ne5 = lambda o: o["n_efectivo"]                                   # noqa: E731
    obj("el rho medio de Colombia deja de reproducir el titular", "datos",
        lambda o: ne5(o)["rho_del_titular"].__setitem__("implicito", 0.02))
    obj("el rho del titular habla de otros municipios", "datos",
        lambda o: ne5(o)["rho_del_titular"].__setitem__("n", 1113))
    obj("vuelve un rho «medido» sobre el mapa al JSON", "datos",
        lambda o: ne5(o)["rho_del_titular"].__setitem__("estimado", 0.0021195))
    obj("el n_eff de la fórmula deja de imprimirse igual que el exacto", "datos",
        lambda o: ne5(o)["exacto_campo"][4].__setitem__("n_eff_formula", 5.2))
    obj("el n_eff exacto del módulo 5 se queda sin la fila de phi = 4", "datos",
        lambda o: ne5(o)["exacto_campo"][4].__setitem__("phi", 5))
    obj("la demostración del centrado cambia de réplicas", "datos",
        lambda o: ne5(o)["centrado"].__setitem__("nrep", 500))
    obj("el rho medio verdadero no es el de la fila de phi = 4", "datos",
        lambda o: ne5(o)["centrado"].__setitem__("rho_medio_verdadero", 0.17394))
    obj("el promedio centrado deja de ser el mismo en todas las réplicas", "datos",
        lambda o: ne5(o)["centrado"].__setitem__("centrado_max", 0.0021195))
    obj("sobre la deserción el promedio centrado no es -1/(n-1)", "datos",
        lambda o: ne5(o)["centrado"]["colombia"].__setitem__("centrado", 0.0021195))
    obj("con la media verdadera el promedio ya no apunta al rho medio", "datos",
        lambda o: ne5(o)["centrado"]["con_media_verdadera"].__setitem__("media", 0.05))
    obj("la dispersión entre réplicas baja del rho medio", "datos",
        lambda o: ne5(o)["centrado"]["con_media_verdadera"].__setitem__("sd", 0.1))
    obj("el proceso simulado deja de tener varianza 1", "datos",
        lambda o: o["inferencia"].__setitem__("sigma", 2))
    obj("la tabla del techo pierde la fila de la retícula del módulo 4", "datos",
        lambda o: ne5(o)["techo"]["rejilla"][1].__setitem__("k", 17))
    obj("la tabla del techo cambia de alcance", "datos",
        lambda o: ne5(o)["techo"].__setitem__("phi", 8))
    obj("factor_n deja de ser el cociente de los extremos de la tabla", "datos",
        lambda o: ne5(o)["techo"].__setitem__("factor_n", 16))
    obj("al rellenar el último salto deja de ser pequeño", "datos",
        lambda o: ne5(o)["techo"].__setitem__("ultimo_salto_pct", 3.0))
    obj("la última fila del relleno se queda lejos de su techo", "datos",
        lambda o: ne5(o)["techo"].__setitem__("falta_techo_pct", 2.0))
    obj("una fila del relleno supera 1/rho_inf", "datos",
        lambda o: ne5(o)["techo"]["rejilla"][0]["relleno"].__setitem__("n_eff", 5.5))
    obj("techo_inf deja de ser el inverso de rho_inf", "datos",
        lambda o: ne5(o)["techo"].__setitem__("rho_inf", 0.25))
    obj("el techo del ejemplo del módulo 5 deja de ser 1/rhos[1]", "datos",
        lambda o: ne5(o)["caso_quiz"].__setitem__("techo_otro", 50))
    # Una fórmula escrita con UNA barra invertida en el ensamblador: Python la
    # convierte en un carácter de control y el HTML sale con las cifras bien
    # y la fórmula rota. Pasó de verdad al reescribir este módulo.
    txt("una fórmula del módulo 5 se escribe con una sola barra invertida", "ensamblador",
        "Hay dos maneras de pasar de", "Hay dos \\bar maneras de pasar de")
    obj("la corrección por s² del rho de Colombia deja de ser una rebaja", "datos",
        lambda o: ne5(o)["rho_del_titular"].__setitem__("implicito_con_s2", 0.02))
    obj("al ampliar el rho medio deja de caer", "datos",
        lambda o: ne5(o)["techo"]["rejilla"][3]["ampliacion"].__setitem__("rho_medio", 0.5))

    # --- Ejercicio 3: el n efectivo al revés (R1 · T1.2) -----------------
    #
    # El ejercicio se rehízo sobre el archivo público del Taller 1 y el
    # remuestreo por bloques. Sus guardas leen lo que la lectura AFIRMA —«la
    # red actual ya la supera», «siempre entre 25 y 50»— y que el ejercicio
    # se pueda hacer desde fuera. Una inyección por guarda.
    e3g = lambda o: o["e3"]["solucion"]       # noqa: E731
    obj("el ejercicio 3 enlaza un archivo que no está en el repo", "soluciones",
        lambda o: e3g(o).__setitem__("archivo", "entrega/datos/no_existe.gpkg"))
    obj("el ejercicio 3 vuelve a leer el dato que no se publica", "soluciones",
        lambda o: e3g(o).__setitem__("archivo",
                                     "precalculo/salidas/cap1_soluciones.json"))
    txt("el ejercicio 3 pierde el enlace de descarga", "ensamblador",
        "{ejercicio(3, S['e3'], datos=E3_DATOS, codigo=E3_CODIGO)}",
        "{ejercicio(3, S['e3'], codigo=E3_CODIGO)}")
    obj("ejercicio 3: el remuestreo por bloques deja de ensanchar", "soluciones",
        lambda o: e3g(o).__setitem__("n_eff", 417.39417))
    obj("ejercicio 3: vuelve el rho de las bandas", "soluciones",
        lambda o: e3g(o).__setitem__("rho_medio", 0.0314555721))
    obj("ejercicio 3: la bandera dice que 50 independientes se alcanzan", "soluciones",
        lambda o: e3g(o).__setitem__("objetivo_50_alcanzable", True))
    obj("ejercicio 3: con otra semilla el techo pasa de 50", "soluciones",
        lambda o: e3g(o)["otras_semillas"].__setitem__("techo_max", 51.73941))
    obj("ejercicio 3: las estaciones para 25 se redondean hacia abajo", "soluciones",
        lambda o: e3g(o).__setitem__("estaciones_para_25", 56))
    obj("ejercicio 3: la lectura cita un techo que no es el del JSON", "soluciones",
        lambda o: e3g(o).__setitem__("techo", 44.1739417))
    obj("ejercicio 3: el promedio centrado sale positivo", "soluciones",
        lambda o: e3g(o).__setitem__("centrado_todos_los_pares", 0.0027777778))
    obj("ejercicio 3: la lectura vuelve a la fórmula de equicorrelación", "soluciones",
        lambda o: o["e3"].__setitem__(
            "lectura", o["e3"]["lectura"] + " Es la fórmula de equicorrelación."))
    obj("ejercicio 3: vuelve el correlograma por bandas al JSON", "soluciones",
        lambda o: e3g(o).__setitem__("moran_por_banda", [0.41739, 0.21739]))
    # Segunda vuelta: el jackknife, los pesos por filas y los residuos. El
    # archivo sin versionar lo dispara ya el primer mutante de esta familia
    # (un archivo que no existe tampoco está en git).
    jkg = lambda o: e3g(o)["jackknife"]       # noqa: E731
    obj("ejercicio 3: el jackknife pierde un departamento", "soluciones",
        lambda o: jkg(o)["por_departamento"].pop(3))
    obj("ejercicio 3: el máximo del jackknife no es el de su lista", "soluciones",
        lambda o: jkg(o)["maximo"].__setitem__("techo", 61.73941))
    obj("ejercicio 3: ningún departamento voltea ya la respuesta", "soluciones",
        lambda o: (jkg(o)["maximo"].__setitem__("techo", 47.9),
                   [d.__setitem__("techo", 47.9) for d in jkg(o)["por_departamento"]
                    if d["departamento"] == jkg(o)["maximo"]["departamento"]],
                   jkg(o).__setitem__("n_sobre_objetivo", 0)))
    obj("ejercicio 3: el techo de la red sale del recorrido del jackknife", "soluciones",
        lambda o: (jkg(o)["minimo"].__setitem__("techo", 20.5),
                   [d.__setitem__("techo", 20.5) for d in jkg(o)["por_departamento"]
                    if d["departamento"] == jkg(o)["minimo"]["departamento"]]))
    obj("ejercicio 3: la semilla mueve el techo más que el dato", "soluciones",
        lambda o: e3g(o)["otras_semillas"].__setitem__("techo_min", 30.17394))
    obj("ejercicio 3: la lectura nombra un departamento y el JSON otro", "soluciones",
        lambda o: jkg(o)["minimo"].__setitem__("departamento", "Santander"))
    obj("ejercicio 3: la tabla pierde el techo sin el departamento que voltea", "soluciones",
        lambda o: o["e3"].__setitem__(
            "pasos", [p for p in o["e3"]["pasos"]
                      if not p["paso"].endswith("sin " + jkg(o)["maximo"]["departamento"])]))
    obj("ejercicio 3: el promedio con pesos por filas sale negativo", "soluciones",
        lambda o: e3g(o)["pesos_filas"]["promedio"].__setitem__(0, -0.0027777778))
    obj("ejercicio 3: la lectura cita un promedio por filas que no es el del JSON", "soluciones",
        lambda o: e3g(o)["pesos_filas"]["promedio"].__setitem__(2, 0.0241739))
    obj("ejercicio 3: el techo de los residuos deja de pasar de 50", "soluciones",
        lambda o: (e3g(o)["residuos"].__setitem__("techo", 48.17394),
                   e3g(o)["residuos"].__setitem__("objetivo_50_alcanzable", False)))
    obj("ejercicio 3: la correlación de los residuos no se despeja de su n_eff", "soluciones",
        lambda o: e3g(o)["residuos"].__setitem__("rho_medio", 0.0201739))
    obj("ejercicio 3: las estaciones para 50 con los residuos, mal redondeadas", "soluciones",
        lambda o: e3g(o)["residuos"].__setitem__(
            "estaciones_para_50", e3g(o)["residuos"]["estaciones_para_50"] + 2))
    obj("ejercicio 3: la lectura cita una caída de la correlación que no es la del JSON",
        "soluciones", lambda o: e3g(o)["residuos"].__setitem__("caida_rho_pct", 31.73941))
    obj("ejercicio 3: la altitud deja de explicar casi toda la temperatura", "soluciones",
        lambda o: e3g(o)["residuos"].__setitem__("r2", 0.4173941))
    obj("ejercicio 3: el enunciado pierde el apartado (d)", "soluciones",
        lambda o: o["e3"].__setitem__("enunciado", o["e3"]["enunciado"].replace("(d) ", "")))

    # --- Módulo 4: las dos rejillas del campo gaussiano (T1.2) ----------
    obj("un campo simulado se queda sin fila de cifras", "mapas",
        lambda o: o["campos"].append(dict(o["campos"][0], phi=99.0)))
    obj("el campo y su fila dejan de traer la misma rho_vecino", "mapas",
        lambda o: o["campos"][3].__setitem__("rho_vecino", 0.4173941))

    # --- Módulo 4: el puente de phi al factor (T2.2) --------------------
    #
    # Las cifras del recuadro «De dónde sale el destrozo» salen ahora de R,
    # no del ensamblador, y su lectura del simulador estrena dos filas. Si
    # R dejara de publicar un campo, la prosa imprimiría `NaN` y los dos
    # auditores seguirían en verde: ninguno mira el cableado.
    obj("una fila del módulo 4 pierde una cifra del puente", "datos",
        lambda o: o["inferencia"]["rejilla"][2].pop("efecto_diseno"))
    obj("la inflación de varianza deja de ser el factor al cuadrado", "datos",
        lambda o: o["inferencia"]["rejilla"][5].__setitem__(
            "inflacion_varianza", 41.739417))
    obj("el efecto de diseño deja de ser n/n_eff", "datos",
        lambda o: o["inferencia"]["rejilla"][1].__setitem__(
            "efecto_diseno", 41.739417))
    obj("con phi=4 los dos cocientes se cruzan y la prosa queda del revés", "datos",
        lambda o: o["inferencia"]["rejilla"][4].__setitem__(
            "inflacion_varianza", 30.417394))
    obj("E[s^2] deja de ser menor que sigma^2 y la explicación se cae", "datos",
        lambda o: o["inferencia"]["rejilla"][4].__setitem__("s2_esperada", 1.4173941))
    obj("la varianza marginal declarada deja de ser 1", "datos",
        lambda o: o["inferencia"].__setitem__("sigma", 4.1739))
    obj("la escala de h se queda en blanco", "datos",
        lambda o: o["inferencia"].__setitem__("escala_h", "   "))
    # La fila de phi = 4 es de la que sale TODO el módulo. Sin ella el
    # ensamblador tiene que parar diciendo qué falta, no reventar con un
    # StopIteration pelado — que es el error de T1.3.i.
    obj("la rejilla se queda sin la fila de phi = 4", "datos",
        lambda o: o["inferencia"].__setitem__(
            "rejilla", [f for f in o["inferencia"]["rejilla"] if f["phi"] != 4]))

    # --- Módulo 6: mapa, curva y lectura (T1.3) -------------------------
    obj("falta el mapa de una realización", "mapas",
        lambda o: o.__setitem__("realizaciones", o["realizaciones"][:2]))
    obj("las dos listas del módulo 6 van en distinto orden", "mapas",
        lambda o: o["realizaciones"][2].__setitem__("id", 1))
    obj("el mapa de una realización no es el de su fila", "mapas",
        lambda o: o["realizaciones"][0].__setitem__("media_espacial", 0.4173941))
    obj("la sd del mapa no es la de su fila", "mapas",
        lambda o: o["realizaciones"][1].__setitem__("sd_espacial", 0.4173941))
    obj("un mapa del módulo 6 vuelve a la rejilla de 28×28", "mapas",
        lambda o: o["realizaciones"][0].__setitem__("nx", 28))
    obj("una curva del módulo 6 pierde un rezago", "datos",
        lambda o: o["realizaciones_vistas"][1].__setitem__(
            "variograma", o["realizaciones_vistas"][1]["variograma"][:7]))
    obj("una realización se sale de la banda y la prosa no se entera", "datos",
        lambda o: o["realizaciones_vistas"][1].__setitem__("lags_fuera_banda", 2))
    obj("ya no son las tres primeras del lote", "datos",
        lambda o: o["una_realizacion"]["medias_muestra"].__setitem__(0, 0.4173941))
    obj("las tres curvas se vuelven la misma", "datos",
        lambda o: [r.__setitem__("variograma",
                                 list(o["realizaciones_vistas"][0]["variograma"]))
                   for r in o["realizaciones_vistas"]])

    # --- R1 · T1.4: módulos 2, 6 y 10 y la pregunta del gráfico ----------
    # Una inyección por guarda nueva. Todas entran por el JSON de cifras:
    # lo que vigilan es que la FRASE siga siendo cierta si el dato cambia.
    obj("el perímetro urbano deja de caber en el Distrito", "datos",
        lambda o: o["colombia"]["puntual"].__setitem__(
            "n_urbana", o["colombia"]["puntual"]["n_dc"]))
    obj("lo que el Distrito añade al perímetro deja de estar casi vacío", "datos",
        lambda o: o["colombia"]["puntual"].__setitem__(
            "area_dc_km2", o["colombia"]["puntual"]["area_urbana_km2"] + 10))
    obj("la intensidad del perímetro deja de superar a la del Distrito", "datos",
        lambda o: o["colombia"]["puntual"].__setitem__("factor_lambda", 0.9173941))
    obj("el teórico de la clase pierde un rezago", "datos",
        lambda o: o["una_realizacion"]["variograma"].__setitem__(
            "teorico_clase", o["una_realizacion"]["variograma"]["teorico_clase"][:7]))
    obj("el teórico de la clase 1 vuelve a ser gamma(1)", "datos",
        lambda o: o["una_realizacion"]["variograma"]["teorico_clase"].__setitem__(
            0, o["una_realizacion"]["variograma"]["teorico"][0]))
    obj("la media de las realizaciones cae sobre gamma(1) y no sobre la clase", "datos",
        lambda o: o["una_realizacion"]["variograma"]["media"].__setitem__(
            0, o["una_realizacion"]["variograma"]["teorico"][0]))
    obj("un desvío publicado vuelve a medirse contra gamma en h entero", "datos",
        lambda o: o["realizaciones_vistas"][1].__setitem__(
            "desvio_rel_max",
            max(abs(v - t) / t for v, t in zip(
                o["realizaciones_vistas"][1]["variograma"],
                o["una_realizacion"]["variograma"]["teorico"]))))
    obj("la referencia uniforme no usa tantos puntos como estaciones", "datos",
        lambda o: o["diseno_modelo"]["referencia_uniforme"].__setitem__("n_puntos", 360))
    obj("los cuantiles de la referencia uniforme se desordenan", "datos",
        lambda o: o["diseno_modelo"]["referencia_uniforme"].__setitem__("razon_p05", 91.73941))
    obj("la red deja de estar muy por encima de la referencia uniforme", "datos",
        lambda o: o["diseno_modelo"].__setitem__("razon_areas", 917.3941))
    # --- R4 · T4.2, tramo B: los tres paros nuevos, con el dato que los dispara.
    obj("R4: las estaciones con más territorio dejan de ser las bajas", "datos",
        lambda o: o["diseno_modelo"]["mayores"].__setitem__("alt_media", 1407.0))
    obj("R4r3: las estaciones bajas dejan de estar submuestreadas", "datos",
        lambda o: o["diseno_modelo"]["bajas"].__setitem__("pct_area", 9.99))
    obj("R4: spatstat pasa a necesitar sf", "datos",
        lambda o: (o["ecosistema"]["sin_sf"].remove("spatstat"),
                   o["ecosistema"]["necesitan_sf"].append("spatstat")))
    obj("R4: el precálculo deja de publicar la licencia de un archivo del extracto", "datos",
        lambda o: o["ecosistema"]["licencias_datos"].pop())
    obj("«veces la mediana» deja de ser el cociente de sus dos cifras", "datos",
        lambda o: o["diseno_modelo"]["referencia_uniforme"].__setitem__(
            "red_sobre_mediana", 41.73941))
    obj("el promedio de las medias deja de estar sobre la media verdadera", "datos",
        lambda o: o["una_realizacion"].__setitem__("media_de_las_medias", 0.2173941))
    obj("el e.e. real deja de crecer con el alcance", "datos",
        lambda o: o["inferencia"]["rejilla"][-1].__setitem__("ee_real", 0.0717394))

    # --- Módulo 1: la serie del brote (T1.4) ----------------------------
    obj("las tres series del brote dejan de medir lo mismo", "datos",
        lambda o: o["snow"].__setitem__("serie_ataques", o["snow"]["serie_ataques"][:-1]))
    obj("la serie se recorta por la cola", "datos",
        lambda o: (o["snow"].__setitem__("serie_fecha", o["snow"]["serie_fecha"][:-1]),
                   o["snow"].__setitem__("serie_ataques", o["snow"]["serie_ataques"][:-1]),
                   o["snow"].__setitem__("serie_muertes", o["snow"]["serie_muertes"][:-1])))
    obj("los días con y sin fecha dejan de sumar los de la tabla", "datos",
        lambda o: o["snow"].__setitem__("n_dias_sin_fecha",
                                        o["snow"]["n_dias_sin_fecha"] + 1))
    obj("el día del mango se queda sin víspera", "datos",
        lambda o: o["snow"].__setitem__("fecha_mango", o["snow"]["serie_fecha"][0]))
    obj("los ataques anteriores al mango dejan de ser los de la serie", "datos",
        lambda o: o["snow"].__setitem__("ataques_antes_mango",
                                        o["snow"]["ataques_antes_mango"] + 5))
    obj("los ataques del día del mango no son los de la serie", "datos",
        lambda o: o["snow"].__setitem__("ataques_dia_mango",
                                        o["snow"]["ataques_dia_mango"] + 1))
    obj("antes y desde el mango dejan de sumar el total", "datos",
        lambda o: o["snow"].__setitem__("ataques_desde_mango",
                                        o["snow"]["ataques_desde_mango"] + 3))
    obj("las muertes de la serie no son las de la tabla", "datos",
        lambda o: o["snow"].__setitem__("muertes_tabla",
                                        o["snow"]["muertes_tabla"] + 2))
    obj("el porcentaje que dibuja el acumulado no es su cociente", "datos",
        lambda o: o["snow"].__setitem__("pct_ataques_antes_mango", 50.0))
    obj("el pico publicado no es el de la serie", "datos",
        lambda o: o["snow"].__setitem__("ataques_pico", o["snow"]["ataques_pico"] + 1))

    # --- Módulo 3: las tres series del correlograma (T1.4) --------------
    obj("dos series del correlograma dejan de compartir rejilla", "datos",
        lambda o: o["tobler"]["permutado"]["bandas"][0].__setitem__(
            "d2", o["tobler"]["permutado"]["bandas"][0]["d2"] + 1))
    obj("E[I] deja de ser una sola recta para las tres", "datos",
        lambda o: o["tobler"]["residuos_altitud"].__setitem__("esperado", -0.5))
    obj("la caída por altitud no es la de las dos series que compara", "datos",
        lambda o: o["tobler"].__setitem__("caida_por_altitud_pct", 12.34567))

    # --- T2.4 · el mapa del módulo 7 y el caso que señala ---------------
    #
    # El defecto que estas guardas persiguen es el más silencioso del
    # capítulo: el mapa sale igualmente bonito señalando el condado de al
    # lado, resaltando otras celdas o escribiendo los cinco números en el
    # orden equivocado. Ninguno de esos tres rompe el HTML ni deja rastro en
    # la consola, y el auditor de prosa —que mira cifras— los daría por
    # buenos porque las cifras siguen siendo las de R.
    obj("el mapa resalta un condado y el precálculo señala otro", "mapas",
        lambda o: o["agregacion"].__setitem__("resaltado", 67))
    obj("una celda resaltada del mapa no es la que publica el precálculo", "mapas",
        lambda o: o["agregacion"]["lineas_resaltadas"].__setitem__(0, 43))
    obj("la rejilla del mapa pierde rectángulos", "mapas",
        lambda o: o["agregacion"].__setitem__("n_lineas", 96))
    # La rejilla se construyó sobre el State Plane. Con el mapa en otro CRS
    # las dos capas serían de dos Carolinas del Norte distintas.
    obj("el mapa del módulo 7 se va a otra proyección", "mapas",
        lambda o: o["agregacion"].__setitem__("crs", 32617))
    # El orden. Los rótulos de las celdas se emparejan POR POSICIÓN, así que
    # invertir el reparto escribe los cinco números correctos en cinco sitios
    # equivocados — y el mapa no se queja.
    obj("el reparto y las celdas tocadas van en distinto orden", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "reparto", list(reversed(
                o["agregacion_soporte"]["nc"]["condado_caso"]["reparto"]))))
    obj("una celda se queda sin su fila de reparto", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "reparto", o["agregacion_soporte"]["nc"]["condado_caso"]["reparto"][:4]))
    obj("lo que aporta el condado deja de ser k por su conteo", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "aporte_predicado", 176))
    obj("el exceso deja de ser lo que aporta de más", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "exceso", 100))
    obj("los excesos dejan de sumar la inflación del titular", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "exceso_total", 1904))
    obj("el condado del caso pasa a tocar una sola celda", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "n_celdas_toca", 1))
    obj("la celda del roce deja de ser un roce", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "roce_pct", 14.1739417))
    obj("el reparto deja de cubrir el condado entero", "datos",
        lambda o: o["agregacion_soporte"]["nc"]["condado_caso"].__setitem__(
            "fraccion_total_pct", 96.4173941))

    # --- R1 · T1.6: lo que afirman los módulos 3, 4, 6 y 7 y el ejercicio 2 --
    #
    # Una inyección por guarda nueva. Como en el módulo 5, lo que se ataca son
    # las frases que unen las cifras: «solo N de las 361», «por encima», «no
    # es ruido», «muy desiguales», «el extremo lo pone», «bastante menos»,
    # «inequívoca», «varía N veces más», «por debajo».
    SERIES3 = ("ideam", "residuos_altitud", "permutado")

    def banda3(o, i, n_con, esperado=None, programa=None):
        """La misma banda, en las tres series: así no salta la guarda de la rejilla común."""
        n_ = o["colombia"]["geo"]["n"]
        for nombre in SERIES3:
            b = o["tobler"][nombre]["bandas"][i]
            b["n_con_vecinos"] = n_con
            b["esperado"] = -n_con / (n_ * (n_ - 1)) if esperado is None else esperado
            b["esperado_programa"] = -1 / (n_con - 1) if programa is None else programa
    obj("la E[I] por banda de una serie deja de ser la de las otras", "datos",
        lambda o: o["tobler"]["residuos_altitud"]["bandas"][0].__setitem__("n_con_vecinos", 251))
    obj("la E[I] de una banda deja de ser -n'/(n(n - 1))", "datos",
        lambda o: banda3(o, 2, o["tobler"]["ideam"]["bandas"][2]["n_con_vecinos"], -0.0031))
    obj("la esperanza que imprime el programa deja de ser -1/(n' - 1)", "datos",
        lambda o: banda3(o, 2, o["tobler"]["ideam"]["bandas"][2]["n_con_vecinos"], programa=-0.0031))
    obj("las permutaciones pasan a respaldar la convención del programa", "datos",
        lambda o: o["tobler"]["permutacion_banda1"].__setitem__(
            "media", o["tobler"]["ideam"]["bandas"][0]["esperado_programa"]))
    obj("en la primera banda todas las estaciones tienen vecinos", "datos",
        lambda o: banda3(o, 0, o["colombia"]["geo"]["n"]))
    obj("en la última banda alguna estación se queda sin vecinos", "datos",
        lambda o: banda3(o, -1, o["colombia"]["geo"]["n"] - 3))
    ir4 = lambda o: o["inferencia_real"]                              # noqa: E731

    def replicas_abajo(o):
        r = ir4(o)["replicas"]
        r["desvio_esperanza"] = -abs(r["desvio_esperanza"])
        r["esperanza_bloques"] = ir4(o)["media"] + r["desvio_esperanza"]
    obj("la esperanza de las réplicas por bloques pasa a quedar por debajo de la media muestral",
        "datos", replicas_abajo)
    obj("el desvío de la esperanza pasa a ser ruido", "datos",
        lambda o: ir4(o)["replicas"].__setitem__("emc_esperanza", 0.01))
    obj("las réplicas de la tabla se salen de su ruido alrededor de la esperanza", "datos",
        lambda o: ir4(o)["replicas"].__setitem__("media_bloques", 3.48))
    obj("el error estándar jackknife no sale de la lista ni supera a medio recorrido", "datos",
        lambda o: ir4(o)["sin_un_departamento"].__setitem__("ee_jackknife_factor", 0.3))
    obj("el tamaño efectivo, con tres e.e. jackknife, deja de quedar muy lejos de los municipios", "datos",
        lambda o: ir4(o)["sin_un_departamento"].__setitem__("ee_jackknife_n_eff", 80.0))
    obj("el e.e. jackknife del tamaño efectivo baja del 25 % de la cifra", "datos",
        lambda o: ir4(o)["sin_un_departamento"].__setitem__("ee_jackknife_n_eff_pct", 20.0))
    obj("la z de una I departamental igual a la municipal se sale de entre las dos z", "datos",
        lambda o: o["escala"].__setitem__("z_departamental_si_igual", 25.0))
    obj("el ejercicio 3 publica un e.e. jackknife que su lectura no cita", "soluciones",
        lambda o: o["e3"]["solucion"]["jackknife"].__setitem__("ee_techo", 5.0))
    obj("las réplicas i.i.d. se separan de la media muestral", "datos",
        lambda o: ir4(o)["replicas"].__setitem__("desvio_iid", 0.002))
    obj("los departamentos dejan de ser de tamaños muy desiguales", "datos",
        lambda o: ir4(o)["replicas"].__setitem__("bloque_min", 20))
    obj("la lista de un departamento menos no cuadra con el módulo", "datos",
        lambda o: ir4(o)["sin_un_departamento"].__setitem__("n_departamentos_quedan", 33))
    obj("el recorrido sin un departamento no es el de su lista", "datos",
        lambda o: ir4(o)["sin_un_departamento"].__setitem__("factor_min", 3.5))
    obj("el extremo que la prosa nombra es otro departamento", "datos",
        lambda o: ir4(o)["sin_un_departamento"].__setitem__(
            "extremo", dict(ir4(o)["sin_un_departamento"]["por_departamento"][0])))
    obj("sin el departamento del extremo el factor ya no baja", "datos",
        lambda o: ir4(o).__setitem__("factor", 3.0))
    obj("el titular del módulo se sale del recorrido sin un departamento", "datos",
        lambda o: ir4(o).__setitem__("n_eff", 50.0))
    obj("cambiar de semilla mueve tanto como quitar un departamento", "datos",
        lambda o: ir4(o)["otras_semillas"].update(n_eff_min=40.0, n_eff_max=80.0))
    obj("el alfa de la prueba del módulo 6 no es el porcentaje que debería rechazar", "datos",
        lambda o: o["inferencia"].__setitem__("alfa", 0.01))
    obj("la I municipal deja de ser inequívoca", "datos",
        lambda o: o["escala"].__setitem__("z_municipal", 1.2))
    obj("la I departamental deja de variar más que la municipal", "datos",
        lambda o: o["escala"].update(razon_ee=0.8, ee_departamental=0.8 * o["escala"]["ee_municipal"]))
    obj("un intervalo del ejercicio 2 deja de estar centrado en la media", "soluciones",
        lambda o: o["e2"]["solucion"]["ic_bloques"].__setitem__(
            1, o["e2"]["solucion"]["ic_bloques"][1] + 0.4))

    def e2_al_otro_lado(o):
        e = o["e2"]["solucion"]
        e["desvio_esperanza"] = -e["desvio_esperanza"]
        e["esperanza_replicas_bloques"] = e["media"] + e["desvio_esperanza"]
    obj("las réplicas del ejercicio 2 caen al otro lado de lo que dice la lectura", "soluciones",
        e2_al_otro_lado)

    # --- El presupuesto de geometría ------------------------------------
    obj("la geometría se sale del presupuesto de 120 KB", "mapas",
        lambda o: o["nc"].__setitem__("relleno", "x" * 70_000))

    # --- Los seis paros duros (T2.2b) -----------------------------------
    #
    # El ensamblador para de dos formas. `problemas.append(…)` acumula y
    # sigue: son las guardas que miran el RESULTADO, y el informe las junta
    # todas antes de rendirse. `sys.exit("PARADO: …")` no puede seguir: son
    # las que miran el ENSAMBLADO MISMO —que el ancla exista, que la región
    # no se pase ni se quede corta, que el archivo de entrada esté— y sin
    # ellas lo que sale no es un capítulo con un defecto sino un capítulo a
    # medio construir. Ése es el fallo de T0.5: el ancla de cierre encontrada
    # 270 líneas más abajo se llevó `renderNavigation`, el archivo salió MÁS
    # GRANDE que la plantilla y el informe, en verde.
    #
    # Llevaban ahí desde que se escribieron y ninguna se había visto
    # disparar. Cuatro viven en `reemplaza_region()` y `sustituye()`, que es
    # la maquinaria que T4.1 va a mover al retropropagar el motor `.geomapa`:
    # cubrirlas antes convierte ese cambio en uno vigilado.

    # (1) y (5) ENVENENAN LA PLANTILLA, y pueden porque estas dos guardas
    # cuentan su ancla en el documento en curso, antes de sustituir nada. Es
    # la distinción que la cabecera explica.
    txt("el ancla de apertura de courseData aparece dos veces", "plantilla",
        "    const courseData = {",
        "    const courseData = {\n    const courseData = {")

    # El tope MÁXIMO: el cierre encontrado DEMASIADO LEJOS. Se aprieta el tope
    # en vez de mover el ancla de cierre —es la misma avería vista desde el
    # otro lado, y no depende de qué haya hoy en la plantilla.
    txt("la región de los doce módulos se pasa del tope", "ensamblador",
        "max_lineas=600", "max_lineas=5")

    # El tope MÍNIMO: el cierre encontrado DEMASIADO PRONTO, que es el fallo
    # de T1.2 —el `\n    };\n` que casó con el final del primer simulador de
    # demostración y dejó vivos los otros dos, con el archivo bien formado y
    # la consola limpia—. La región de `courseData` no llega a 99 líneas.
    txt("la región de courseData se queda corta", "ensamblador",
        "max_lineas=20)", "max_lineas=20, min_lineas=99)")

    # El ancla que NO aparece, la hermana de la (1) en `sustituye`. Se le
    # cambia una letra al literal que busca —«capítulo» sin tilde—, que es
    # exactamente lo que pasa el día que alguien retoca la plantilla y no el
    # ensamblador. Se parchea el ENSAMBLADOR y no la plantilla a propósito:
    # así la guarda cuenta 0, no 2, y se prueba el otro lado del `!= 1`.
    txt("el ancla del título ya no está en la plantilla", "ensamblador",
        "<title>Plantilla de capítulo — Estadística Espacial</title>",
        "<title>Plantilla de capitulo — Estadística Espacial</title>")

    txt("el mapa de demostración se registra dos veces", "plantilla",
        "    GEOMAPAS['demo-mapa'] = { fuente:",
        "    GEOMAPAS['demo-mapa'] = null;\n"
        "    GEOMAPAS['demo-mapa'] = { fuente:")

    # (6) La única que no se puede probar escribiendo un archivo roto: se
    # dispara en `_ruta()`, al arrancar, cuando la ruta que apunta una de las
    # variables de entorno no existe. Es la guarda que sostiene el convenio
    # de redirección entero —el que permite que este arnés sea de solo
    # lectura sobre el árbol de verdad—, así que probarla es probar que un
    # `CAP1_DATOS` mal escrito para en seco en vez de ensamblar en silencio
    # con los datos publicados.
    falta("el JSON de datos no está donde apunta la variable de entorno", "datos")

    # --- R2 · T2.4: las tres gráficas nuevas ------------------------------
    #
    # Una inyección por guarda, como en R1. Se atacan las frases que la prosa
    # pone entre las cifras —«ninguna llega», «la reproducen», «algo más»,
    # «muy por encima», «ya no se distingue», «en ninguna», «casi la misma»,
    # «una muestra de ella», «a un lado y a otro»— y el cableado de lo que el
    # navegador dibuja: el histograma, la franja y los cien segmentos.
    al_ = lambda o: o["snow"]["aleatorizacion"]                      # noqa: E731
    ev_ = lambda o: o["tobler"]["envolvente"]                        # noqa: E731
    ci_ = lambda o: o["inferencia"]["cien_ic"]                       # noqa: E731
    # Módulo 1.
    obj("T2.4 m1: el histograma de la nula deja de sumar las recolocaciones", "datos",
        lambda o: al_(o)["hist_frec"].__setitem__(0, al_(o)["hist_frec"][0] + 1))
    obj("T2.4 m1: la media publicada de la nula no es la del histograma", "datos",
        lambda o: al_(o).__setitem__("media_nula_pct", al_(o)["media_nula_pct"] + 0.5))
    obj("T2.4 m1: el máximo de la nula en porcentaje no es el de su recuento", "datos",
        lambda o: al_(o).__setitem__("max_nula_pct", 13.5))
    obj("T2.4 m1: una recolocación pasa a alcanzar al observado", "datos",
        lambda o: al_(o).__setitem__("n_mayor_o_igual", 1))
    obj("T2.4 m1: las recolocaciones dejan de reproducir la parte de calle", "datos",
        lambda o: al_(o).__setitem__("emc_media_pct", 0.001))
    obj("T2.4 m1: las partes de calle dejan de sumar la calle entera", "datos",
        lambda o: al_(o)["pct_calle_por_bomba"].__setitem__(0, al_(o)["pct_calle_por_bomba"][0] + 1))
    obj("T2.4 m1: a Broad St le toca menos calle que el reparto ingenuo", "datos",
        lambda o: al_(o).__setitem__("pct_calle_broad", 7.0))
    obj("T2.4 m1: «veces lo que le tocaría por calle» deja de ser su cociente", "datos",
        lambda o: al_(o).__setitem__("razon_sobre_calle", 6.5))
    obj("T2.4 m1: el observado deja de quedar lejísimos de la nula", "datos",
        lambda o: al_(o).__setitem__("z_observado", 4.0))
    # Módulo 3.
    obj("T2.4 m3: la envolvente deja de ir sobre las bandas del correlograma", "datos",
        lambda o: ev_(o)["ideam"][0].__setitem__("d2", 26))
    obj("T2.4 m3: la posición publicada de una banda no es la de su I", "datos",
        lambda o: ev_(o)["ideam"][6].__setitem__("posicion", "debajo"))
    obj("T2.4 m3: la envolvente deja de estar centrada en E[I]", "datos",
        lambda o: ev_(o)["ideam"][2].__setitem__("media", ev_(o)["ideam"][2]["media"] + 0.01))
    # El paro duro: sin banda por debajo no hay párrafo que escribir.
    obj("T2.4 m3: la temperatura se queda sin banda por debajo de la franja", "datos",
        lambda o: ev_(o)["ideam"][5].__setitem__("posicion", "dentro"))
    obj("T2.4 m3: la banda negativa ya no queda bajo todas las permutaciones", "datos",
        lambda o: ev_(o)["ideam"][5].__setitem__("min", -0.09))
    obj("T2.4 m3: la primera banda deja de quedar «muy por encima»", "datos",
        lambda o: ev_(o)["ideam"][0].__setitem__("hi", 0.3))
    obj("T2.4 m3: los residuos dejan de leerse «dentro» entre 175 y 300 km", "datos",
        lambda o: ev_(o)["residuos_altitud"][4].__setitem__("posicion", "encima"))
    obj("T2.4 m3: el recuento de bandas fuera no es el de las posiciones", "datos",
        lambda o: ev_(o).__setitem__("n_fuera_ideam", 5))
    obj("T2.4 m3: la permutación suelta se sale de la franja", "datos",
        lambda o: ev_(o).__setitem__("n_fuera_permutado", 1))
    obj("T2.4 m3: los residuos se leen distinto contra la franja de la temperatura", "datos",
        lambda o: ev_(o)["ideam"][4].__setitem__("lo", -0.01))
    obj("T2.4 m3: las dos envolventes dejan de ser «casi la misma»", "datos",
        lambda o: ev_(o)["residuos_altitud"][0].__setitem__("hi", 0.12))
    obj("T2.4 m3: los cuantiles del pie de la tabla no son los del nivel", "datos",
        lambda o: ev_(o).__setitem__("cuantil_lo_pct", 5))
    # Módulo 4.
    obj("T2.4 m4: los cien intervalos pasan a ser de otro alcance", "datos",
        lambda o: ci_(o).__setitem__("phi", 2))
    obj("T2.4 m4: el recuento publicado no es el de los intervalos dibujados", "datos",
        lambda o: ci_(o).__setitem__("n_cubren_ingenuo", 30))
    obj("T2.4 m4: los cien dejan de ser una muestra de la cobertura publicada", "datos",
        lambda o: next(f for f in o["inferencia"]["rejilla"] if f["phi"] == 4).__setitem__(
            "cobertura", 0.5))
    obj("T2.4 m4: el cociente de los dos semianchos deja de cuadrar", "datos",
        lambda o: ci_(o).__setitem__("razon_semianchos", 6.0))
    obj("T2.4 m4: con el e.e. verdadero la cobertura ya no es la prometida", "datos",
        lambda o: ci_(o).__setitem__("cobertura_exacto", 0.90))
    obj("T2.4 m4: las cien medias caen todas del mismo lado del cero", "datos",
        lambda o: ci_(o).__setitem__("media", [abs(x) for x in ci_(o)["media"]]))
    # Segunda ronda de T2.4: el marco del plano, lo que el eje deja fuera, la
    # suma por bandas, «no es raro», y los dos cocientes del módulo 4.
    obj("T2.4 r2 m1: la tabla de marcos no acaba en las cifras del titular", "datos",
        lambda o: al_(o)["marcos"][-1].__setitem__("pct_calle_broad", 8.7))
    obj("T2.4 r2 m1: en un marco la razón no es el observado entre su parte", "datos",
        lambda o: al_(o)["marcos"][1].__setitem__("razon_sobre_calle", 4.5))
    obj("T2.4 r2 m1: la parte de calle deja de bajar al ensanchar el marco", "datos",
        lambda o: al_(o)["marcos"][0].__setitem__("pct_longitud", 60.0))
    obj("T2.4 r2 m1: con el marco estrecho el dato deja de quedar lejos", "datos",
        lambda o: al_(o)["marcos"][0].__setitem__("z_binomial", 4.0))
    ma_ = lambda o: o["tobler"]["mas_alla"]                          # noqa: E731
    su_ = lambda o: o["tobler"]["sumas"]                             # noqa: E731
    obj("T2.4 r2 m3: las parejas de más allá del eje pasan a quedar dentro", "datos",
        lambda o: ma_(o).__setitem__("posicion", "dentro"))
    obj("T2.4 r2 m3: las sumas por banda dejan de dar -1", "datos",
        lambda o: su_(o).__setitem__("mas_alla", -1.9))
    obj("T2.4 r2 m3: las parejas cortas no son las bandas por encima", "datos",
        lambda o: su_(o).__setitem__("cortas", 11.0))
    obj("T2.4 r2 m3: una banda corta pasa a sumar en negativo", "datos",
        lambda o: (su_(o)["bandas"][0].__setitem__("suma", -1.0),
                   su_(o)["bandas"][1].__setitem__("suma", su_(o)["bandas"][1]["suma"]
                                                   + 1.0 + 1.6567309834)))
    obj("T2.4 r2 m3: casi ninguna permutación se sale en alguna banda", "datos",
        lambda o: ev_(o).__setitem__("pct_alguna_fuera", 4.0))
    obj("T2.4 r2 m4: el cociente de semianchos pasa a ser el factor del recuadro", "datos",
        lambda o: ci_(o).__setitem__(
            "razon_semianchos", next(f for f in o["inferencia"]["rejilla"] if f["phi"] == 4)["factor"]))
    obj("T2.4 r2 m4: el nivel escrito deja de ser el de alfa", "datos",
        lambda o: o["inferencia"].__setitem__("nivel_pct", 90))

    # --- R2 · T2.2: las gráficas y los mapas propios (guardas_de_t22) ----
    txt("T2.2: la banda del marcador vuelve a medirse en píxeles", "ensamblador",
        "const x0 = Math.max(a.left, eje.getPixelForValue(i - medio));",
        "const x0 = x - 10;")
    obj("T2.2: una bomba de Snow se queda sin celda", "mapas",
        lambda o: o["snow"]["celdas"].pop())
    obj("T2.2: dos bombas de Snow se cambian la celda", "mapas",
        lambda o: o["snow"]["celdas"].__setitem__(slice(5, 7), o["snow"]["celdas"][5:7][::-1]))
    obj("T2.2: el mapa de Snow vuelve a llevar pie de leyenda", "mapas",
        lambda o: o["snow"].__setitem__("leyenda", "bomba más próxima"))
    txt("T2.2: la paleta de la plantilla pierde el bermellón", "plantilla",
        "'#E69F00', '#56B4E9', '#009E73', '#B8860B', '#0072B2', '#D55E00',",
        "'#E69F00', '#56B4E9', '#009E73', '#B8860B', '#0072B2', '#D55F00',")
    txt("T2.2: la paleta de la plantilla ya trae el naranja del acento", "plantilla",
        "'#CC79A7', '#525252', '#8B4513', '#6A3D9A', '#00868B', '#C71585',",
        "'#CC79A7', '#525252', '#FF6600', '#6A3D9A', '#00868B', '#C71585',")
    obj("T2.2: la rampa del zinc vuelve a ser lineal", "mapas",
        lambda o: o["meuse"].pop("marcas_escala"))
    obj("T2.2: el Mosa pierde una orilla", "mapas",
        lambda o: o["meuse"]["lineas"].pop())
    obj("T2.2: un punto del Mosa se corre diez metros", "mapas",
        lambda o: o["meuse"]["pts"].__setitem__(0, o["meuse"]["pts"][0] + 10))
    obj("T2.2: un pino se corre una centésima", "mapas",
        lambda o: o["japanesepines"]["pts"].__setitem__(0, o["japanesepines"]["pts"][0] + 41))
    txt("T2.2: la rampa de la temperatura deja de ir de oscuro a claro", "ensamblador",
        '"#cc4778", "#ed7953"', '"#ed7953", "#cc4778"')
    txt("T2.2: la plantilla ya trae una paleta termica", "plantilla",
        "      grises:   ['#f5f5f5',", "      termica: ['#000000', '#ffffff'],\n      grises:   ['#f5f5f5',")
    obj("T2.2: el mapa del IDEAM pierde el contorno", "mapas",
        lambda o: o["ideam"].pop("lineas"))
    obj("T2.2: las franjas de altitud no suman las estaciones", "datos",
        lambda o: o["visto"]["ideam"]["por_altitud"][0].__setitem__("n", 149))
    obj("T2.2: un campo pierde el centro", "mapas",
        lambda o: o["campos"][3].pop("centro"))
    obj("T2.2: una realización va con escala propia", "mapas",
        lambda o: o["realizaciones"][1].__setitem__("rango", [-2.0, 2.0]))
    obj("T2.2: el recuento por clase de un campo no suma", "mapas",
        lambda o: o["campos"][0]["tam"].__setitem__(0, 99))
    # 32 × 8 y no 28 × 28: las celdas siguen siendo 256, así que `tam` sigue
    # sumando y la única guarda que puede saltar es la de la retícula.
    obj("T2.2: el campo vuelve a la rejilla de 28", "mapas",
        lambda o: [(g.__setitem__("nx", 32), g.__setitem__("ny", 8)) for g in o["campos"]])
    obj("T2.2: el campo destacado no es la réplica 1", "mapas",
        lambda o: o["campos"][4].__setitem__("media_espacial", 0.5))
    obj("T2.2: el título del campo vuelve a decir «rango»", "mapas",
        lambda o: o["campos"][4].__setitem__("titulo", "Campo gaussiano, rango = 4"))
    obj("T2.2: la ventana del acercamiento se sale del mapa", "mapas",
        lambda o: o["agregacion"]["zoom"]["caja"].__setitem__(2, o["agregacion"]["caja"][2] + 5000))
    obj("T2.2: el acercamiento declara celdas que no son columnas por filas", "mapas",
        lambda o: o["agregacion"]["zoom"].__setitem__("n_celdas", 21))
    obj("T2.2: una celda del caso queda fuera del acercamiento", "mapas",
        lambda o: o["agregacion"]["zoom"]["caja"].__setitem__(0, o["agregacion"]["zoom"]["caja"][0] + 400000))
    obj("T2.2: el porcentaje de rechazos ya no cabe en un decimal", "datos",
        lambda o: o["una_realizacion"].__setitem__("pct_rechaza_ingenuo", 82.04))
    # Se mueve UN par, no el recuento: con `n_suben` cambiado paraba antes el
    # `PARADO` que exige que los dos recuentos sumen los pares.
    obj("T2.2: los pares que se alejan del 0 no son los que cuenta R", "datos",
        lambda o: next(p for p in o["escala_correlacion"]["pares"]
                       if 0 < p["r_departamental"] < p["r_municipal"] and not p["invierte_signo"])
        .__setitem__("r_departamental", 0.95))
    obj("T2.2: un pliegue se queda sin estaciones", "mapas",
        lambda o: o["ideam"].__setitem__("pliegue_aleatorio",
                                         [1 if v == 10 else v for v in o["ideam"]["pliegue_aleatorio"]]))
    obj("T2.2: los bloques del mapa no tienen los tamaños publicados", "datos",
        lambda o: o["cv_espacial"]["tam_pliegues"].__setitem__(0, 3))
    obj("T2.2: la vecina más próxima ya no separa los dos repartos", "datos",
        lambda o: o["cv_espacial"].__setitem__("vecina_en_su_pliegue_aleatoria", 200))
    obj("T2.2: la barra de los bloques ya no supera la desviación típica", "datos",
        lambda o: o["cv_espacial"].__setitem__("sd_variable", 6.0))
    txt("T2.2: el deslizador de rho pierde el de Colombia", "ensamblador",
        ".concat([0.001, 0.002, 0.005, 0.03, 0.075, 0.15, rt.implicito]))].sort(",
        ".concat([0.001, 0.002, 0.005, 0.03, 0.075, 0.15]))].sort(")
    obj("T2.2: el rho de Colombia cae sobre otra posición del deslizador", "datos",
        lambda o: o["n_efectivo"]["rho_del_titular"].__setitem__("implicito", 0.02))
    txt("T2.2: la cobertura vuelve al lienzo de los errores estándar", "ensamblador",
        'canvas data-panel="cobertura"', 'canvas data-panel="otro"')

    obj("T2.2: los dos recuentos de pares dejan de sumar los pares", "datos",
        lambda o: o["escala_correlacion"].__setitem__("n_suben", 9))
    txt("T2.2: el acento de la plantilla deja de ser el naranja", "plantilla",
        "const GEOMAPA_ACENTO = '#FF6600';", "const GEOMAPA_ACENTO = '#FF6601';")
    txt("T2.2: la plantilla pierde el ámbar que se cambia por amarillo", "plantilla",
        "'#E69F00', '#56B4E9',", "'#E69F01', '#56B4E9',")
    obj("T2.2: las estaciones de San Andrés caen dentro del contorno", "mapas",
        lambda o: o["ideam"]["lineas"].append([0, 3000, 1000, 3000, 1000, 4096, 0, 4096, 0, 3000]))
    obj("T2.2: un par sin estrato deja de acercarse al cero", "datos",
        lambda o: o["escala_correlacion"]["caso_aviso"]["bajan_sin_estrato"][0]
        .__setitem__("r_departamental_n30", -0.5))
    # --- R2 · T2.3 ---
    obj("T2.3: el mapa de Bogotá pierde un borde", "mapas",
        lambda o: o["bogota"]["bordes"].pop("distrito"))
    obj("T2.3: el Distrito sale más denso que el perímetro urbano", "datos",
        lambda o: o["colombia"]["puntual"].__setitem__("lambda_dc", 6.5))
    obj("T2.3: una intensidad de Bogotá no es sus sedes entre su área", "datos",
        lambda o: o["colombia"]["puntual"].__setitem__("area_caja_km2", 4000.0))
    obj("T2.3: el rectángulo de las sedes cabe en el Distrito", "datos",
        lambda o: o["colombia"]["puntual"].__setitem__("pct_caja_fuera_dc", 0.0))
    obj("T2.3: el rectángulo dibujado en Bogotá no ciñe a las sedes", "mapas",
        lambda o: o["bogota"]["bordes"]["caja"][0].__setitem__(0, o["bogota"]["bordes"]["caja"][0][0] - 200))
    obj("T2.3: la lectura de Bogotá pone una sede urbana en el resto del Distrito", "mapas",
        lambda o: o["bogota"]["dentro"].__setitem__(o["bogota"]["dentro"].index(2), 1))
    obj("T2.3: con el rectángulo de los pinos la intensidad baja", "datos",
        lambda o: o["puntual_canonico"]["japanesepines"].__setitem__("lambda_caja", 60.0))
    txt("T2.3: un mapa del módulo 2 pierde su mando de la pregunta", "ensamblador",
        "controles: [interruptorAleatorio('meuse')],", "controles: [],")
    txt("T2.3: el capítulo vuelve a escribir en la paleta del motor", "ensamblador",
        "      const lista = GEOMAPA_CUALITATIVA.slice();",
        "      const lista = GEOMAPA_CUALITATIVA; GEOMAPA_CUALITATIVA[0] = '#F0E442';")
    txt("T2.3: el título de Bogotá se copia con Object.assign y se congela", "ensamblador",
        "    Object.defineProperties(GEOMAPAS['cap1-bogota'], Object.getOwnPropertyDescriptors({",
        "    Object.assign(GEOMAPAS['cap1-bogota'], {",
        "      descripcion: () => DESC1_BOGOTA[bogotaVentana]\n    }));",
        "      descripcion: () => DESC1_BOGOTA[bogotaVentana]\n    });")
    # --- R2 · T2.3, ronda 2: lo que escriben las lecturas, los títulos y las respuestas
    # (las diez del verificador, A–J, más las de R1, N1, N3 y los tercios).
    txt("T2.3b: las tres frases del borde de Bogotá, en orden invertido", "ensamblador",
        "const BOGOTA1_DONDE = ['fuera del Distrito Capital', 'en el Distrito Capital, fuera del perímetro urbano',\n                           'dentro del perímetro urbano, y por tanto del Distrito Capital'];",
        "const BOGOTA1_DONDE = ['dentro del perímetro urbano, y por tanto del Distrito Capital', 'en el Distrito Capital, fuera del perímetro urbano',\n                           'fuera del Distrito Capital'];")
    txt("T2.3b: «entra / no entra» cruzado entre perímetro y Distrito", "ensamblador",
        "(bogotaVentana === 'distrito' ? k >= 1 : k === 2)", "(bogotaVentana === 'distrito' ? k === 2 : k >= 1)")
    txt("T2.3b: la respuesta de Carolina del Norte, la de los puntuales", "ensamblador",
        'id="aleatorio-nc" hidden style="font-size:0.9rem;color:#012820;margin:0.25rem 0 1rem 0;"><strong>Lo aleatorio es el valor de cada unidad.</strong>',
        'id="aleatorio-nc" hidden style="font-size:0.9rem;color:#012820;margin:0.25rem 0 1rem 0;"><strong>Lo aleatorio es dónde.</strong>')
    txt("T2.3b: la clase se lee con los cortes de la siguiente", "ensamblador",
        "de ${n5(d.cortes[k - 1], 2)} a `\n        + `${n5(d.cortes[k], 2)}", "de ${n5(d.cortes[k], 2)} a `\n        + `${n5(d.cortes[k + 1], 2)}")
    txt("T2.3b: el título del perímetro urbano con las sedes del Distrito", "ensamblador",
        "Con el perímetro urbano por ventana: ${miles1(p.n_urbana)}", "Con el perímetro urbano por ventana: ${miles1(p.n_dc)}")
    txt("T2.3b: el zinc del punto vecino", "ensamblador",
        "${miles1(d.marcas[i])} ppm de zinc", "${miles1(d.marcas[(i + 1) % d.n])} ppm de zinc")
    txt("T2.3b: el título de los pinos con la intensidad de la otra ventana", "ensamblador",
        "intensidad estimada ${cifra(p.lambda_caja, 5)}", "intensidad estimada ${cifra(p.lambda, 5)}")
    txt("T2.3b: Snow lee la bomba con los niveles corridos", "ensamblador",
        "d.niveles[d.marcas[i] - 1]", "d.niveles[d.marcas[i] % d.niveles.length]")
    txt("T2.3b: la prosa da al rectángulo de los pinos el área de la ventana", "ensamblador",
        "{n(pc['japanesepines']['area_caja'], 3)} y", "{n(pc['japanesepines']['area'], 3)} y")
    txt("T2.3b: Bogotá rotula su rectángulo como ventana", "ensamblador",
        "etiqueta: PUESTO1(bogotaVentana === 'caja') + BOGOTA1_NOMBRE[bogotaVentana]",
        "etiqueta: 'ventana: ' + BOGOTA1_NOMBRE[bogotaVentana]")
    txt("T2.3b: los pinos rotulan su rectángulo como ventana", "ensamblador",
        "etiqueta: PUESTO1(pinosVentana === 'caja') + PINOS1_NOMBRE[pinosVentana]",
        "etiqueta: 'ventana: ' + PINOS1_NOMBRE[pinosVentana]")
    txt("T2.3b: la respuesta de los pinos deja de decir por qué el rectángulo no vale", "ensamblador",
        "El rectángulo que ciñe a los puntos no es una ventana: lo dibujan",
        "El rectángulo que ciñe a los puntos también sirve: lo dibujan")
    txt("T2.3b: la lectura de Bogotá vuelve a escribir «de el»", "ensamblador",
        "' en la cuenta ' + DE1(BOGOTA1_NOMBRE[bogotaVentana])", "' en la cuenta de ' + BOGOTA1_NOMBRE[bogotaVentana]")
    txt("T2.3b: los siete mapas vuelven a la etiqueta del motor", "ensamblador",
        "Object.keys(ETIQUETA1).forEach(k => { GEOMAPAS[k].etiqueta = ETIQUETA1[k]; });", "")
    # --- R2 · T2.3, ronda 3: las guardas de guardas_de_lecturas, todas en el
    # inventario, y las frases de forma contra su cifra de R (M–X del verificador).
    txt("T2.3c: el documento ya no se ejecuta entero (un error al cargar)", "ensamblador",
        "    let bogotaVentana = 'urbano';\n", "    let bogotaVentana = 'urbano'; null.x;\n")
    txt("T2.3c: Node devuelve algo que no es JSON", "ensamblador",
        'res = json.loads(r.stdout or "{}")', 'res = json.loads("{")')
    txt("T2.3c: Node no devuelve las lecturas", "ensamblador",
        "out: typeof out === 'string' ? JSON.parse(out) : {} }", "out: {} }")
    txt("T2.3c: la lectura se deja la última unidad de cada mapa", "ensamblador",
        "for (let i = 0; i < geomapaNumUnidades(d); i++) L.push(", "for (let i = 0; i < geomapaNumUnidades(d) - 1; i++) L.push(")
    txt("T2.3c: el borde puesto que sí es ventana deja de rotularse así", "ensamblador",
        "noValido ? 'borde puesto, que no es una ventana: ' : 'ventana: ';",
        "noValido ? 'borde puesto, que no es una ventana: ' : 'borde: ';")
    txt("T2.3c: la temperatura de la lectura con dos decimales", "ensamblador",
        "${n5(d.marcas[i], 1)} °C de temperatura media anual", "${n5(d.marcas[i], 2)} °C de temperatura media anual")
    txt("T2.3c: la etiqueta de Carolina del Norte arrastra la leyenda", "ensamblador",
        '"cap1-nc": f"Tasa de muerte súbita infantil en los', '"cap1-nc": f"por 1 000 nacimientos. Tasa de muerte súbita infantil en los')
    txt("T2.3c: la deserción alta, en el norte y el occidente (etiqueta y descripción)", "ensamblador",
        '"cap1-desercion": "valores más altos están en el sur y el oriente del país",',
        '"cap1-desercion": "valores más altos están en el norte y el occidente del país",',
        'f"Los tres valores más altos están en el sur y el oriente del país: "',
        'f"Los tres valores más altos están en el norte y el occidente del país: "')
    txt("T2.3c: la clase más oscura en otro número de zonas", "ensamblador",
        "f\"departamentos repartidos por {ent(len(_ZD['zona']))} zonas del dibujo, \"",
        "f\"departamentos repartidos por {ent(len(_ZD['zona']) + 1)} zonas del dibujo, \"")
    txt("T2.3c: el IDEAM dice «las más cálidas»", "ensamblador",
        "f\"{ent(_VI['ideam']['n_frias'])} más frías, {PATRON1['cap1-ideam']}.\",",
        "f\"{ent(_VI['ideam']['n_frias'])} más cálidas, {PATRON1['cap1-ideam']}.\",")
    txt("T2.3d: el reparto de la clase más oscura, con las zonas al revés", "ensamblador",
        'for z, k in zip(_ZD["zona"], _ZD["n"])])', 'for z, k in zip(_ZD["zona"][::-1], _ZD["n"])])')
    txt("T2.3d: las cálidas de la descripción con el número de las frías", "ensamblador",
        "{ent(_VI['ideam']['n_calidas'])} más cálidas", "{ent(_VI['ideam']['n_frias'])} más cálidas")
    txt("T2.3d: el perímetro urbano acaba «al sur» del corte", "ensamblador",
        "{'al norte' if _MG > 0 else 'al sur'} del corte", "{'al sur' if _MG > 0 else 'al norte'} del corte")
    txt("T2.3d: las frías, donde se concentran las de menor altitud", "ensamblador",
        'f"de mayor altitud")', 'f"de menor altitud")')
    txt("T2.3d: la temperatura «sube» con la altura", "ensamblador",
        "{'baja' if _VI['ideam']['baja_por_km'] > 0 else 'sube'} {n(abs(", "{'sube' if _VI['ideam']['baja_por_km'] > 0 else 'baja'} {n(abs(")
    txt("T2.3d: las estaciones altas del centro con la cifra de otra zona", "ensamblador",
        "{ent(_AL['zonas']['n'][0])} de las {ent(_AL['n'])} estaciones situadas a", "{ent(_AL['zonas']['n'][1])} de las {ent(_AL['n'])} estaciones situadas a")
    txt("T2.3c: la respuesta de Bogotá: el rectángulo cabe en el Distrito", "ensamblador",
        "y se sale del Distrito, así que su área cuenta suelo donde nadie buscó sedes",
        "y cabe en el Distrito, así que su área no cuenta suelo de más")
    txt("T2.3c: la respuesta de los pinos: λ̂ más bajo", "ensamblador",
        "sale siempre más alto que con la ventana del dato", "sale siempre más bajo que con la ventana del dato")
    txt("T2.3c: la pregunta deja de controlar su respuesta", "ensamblador",
        "controla: 'aleatorio-' + ident,", "")
    txt("T2.3c: la lectura de los pinos con x e y cambiadas", "ensamblador",
        "en x = ${p[0].toFixed(3)}, y = ${p[1].toFixed(3)}", "en x = ${p[1].toFixed(3)}, y = ${p[0].toFixed(3)}")
    txt("T2.3c: el zinc alto en el borde sureste", "ensamblador",
        "alinean a lo largo del borde noroeste de la nube", "alinean a lo largo del borde sureste de la nube")
    txt("T2.3c: las cálidas de la descripción se quedan sin su última zona", "ensamblador",
        '+ lista_y([f"{ent(k_)} en el {z_}" for z_, k_ in zip(_CA["zona"], _CA["n"])]) + ".")',
        '+ lista_y([f"{ent(k_)} en el {z_}" for z_, k_ in zip(_CA["zona"][:2], _CA["n"][:2])]) + ".")')
    txt("T2.3c: los tercios dicen «todas dentro del Distrito» siempre", "ensamblador",
        '    + ("todas dentro del Distrito." if _BG_FUERA_SUR == 0 else',
        '    + ("todas dentro del Distrito." if True else')
    obj("T2.3b: el perímetro urbano baja del corte de los tercios", "datos",
        lambda o: o["visto"]["bogota"].__setitem__("margen_urbano_m", -3.0))
    # Ronda 5: lo que el verificador coló en la ronda 4.
    txt("T2.3r5: la etiqueta pone los tres valores «más bajos» en el sur y el oriente", "ensamblador",
        '"cap1-desercion": "valores más altos están en el sur y el oriente del país",',
        '"cap1-desercion": "valores más bajos están en el sur y el oriente del país",')
    txt("T2.3r5: el IDEAM vuelve a «29 de las 37 de 2 560 m o más»", "ensamblador",
        "de las {ent(_AL['n'])} estaciones situadas a \"\n    f\"{ent(_AL['umbral_m'])} m o más están en el {_AL['zonas']['zona'][0]}.",
        "de las {ent(_AL['n'])} de \"\n    f\"{ent(_AL['umbral_m'])} m o más.")
    txt("T2.3r5: el umbral de las más frías es el de las cálidas", "ensamblador",
        "{n(_VI['ideam']['frias_umbral'], 1)} °C o menos", "{n(_VI['ideam']['calidas_umbral'], 1)} °C o menos")
    txt("T2.3r5: el perímetro urbano «no cabe» en el tercio norte", "ensamblador",
        "{'cabe' if _VI['bogota'].get('urbano_en_tercio_norte') else 'no cabe'}",
        "{'no cabe' if _VI['bogota'].get('urbano_en_tercio_norte') else 'cabe'}")
    obj("T2.3r5: R dice que el perímetro urbano no cabe en el tercio norte", "datos",
        lambda o: o["visto"]["bogota"].__setitem__("urbano_en_tercio_norte", False))
    # Ronda 6: lo que el verificador coló en la ronda 5.
    txt("T2.3r6: los tres valores más altos, con los tres más bajos", "ensamblador",
        """({n(f['pct'], 2)} %)" for f in _DS["mayores"]])""",
        """({n(f['pct'], 2)} %)" for f in _DS["menores"]])""")
    txt("T2.3r6: la temperatura va del máximo al mínimo", "ensamblador",
        "{n(_GEO['t_min'], 1)} °C, en azul índigo, a {n(_GEO['t_max'], 1)} °C, en amarillo",
        "{n(_GEO['t_max'], 1)} °C, en azul índigo, a {n(_GEO['t_min'], 1)} °C, en amarillo")
    txt("T2.3r6: los colores de la temperatura, cruzados", "ensamblador",
        "{n(_GEO['t_min'], 1)} °C, en azul índigo, a {n(_GEO['t_max'], 1)} °C, en amarillo",
        "{n(_GEO['t_min'], 1)} °C, en amarillo, a {n(_GEO['t_max'], 1)} °C, en azul índigo")
    obj("T2.3r6: R dice que cabe y el margen es negativo", "datos",
        lambda o: o["visto"]["bogota"].__setitem__("margen_urbano_m", -12.5))
    # Las dos ramas nuevas del mensaje de Bogotá, para verlas disparar.
    txt("T2.3r6: la frase de Bogotá deja de decir si el perímetro cabe en el tercio", "ensamblador",
        'f"en ese tercio y acaba {n(abs(_MG), 1)} m', 'f"en ese tercio, y acaba {n(abs(_MG), 1)} m')
    obj("T2.3r6: R deja de publicar si el perímetro cabe en el tercio norte", "datos",
        lambda o: o["visto"]["bogota"].pop("urbano_en_tercio_norte"))
    # Ronda 7: la frase de los tres más bajos, que no tenía guarda.
    _MEN = """({n(f['pct'], 2)} %)" for f in _DS["menores"]]) + ".")"""
    txt("T2.3r7: los tres valores más bajos, con los tres más altos", "ensamblador",
        _MEN, _MEN.replace('_DS["menores"]', '_DS["mayores"]'))
    txt("T2.3r7: un valor de los tres más bajos, 0.01 más alto", "ensamblador",
        _MEN, _MEN.replace("n(f['pct'], 2)", "n(f['pct'] + 0.01, 2)"))
    txt("T2.3r7: los tres más bajos con un departamento cambiado", "ensamblador",
        _MEN, _MEN.replace('_DS["menores"]', '[*_DS["menores"][:2], dict(_DS["menores"][2], '
                           'departamento=_DS["mayores"][0]["departamento"])]'))

    # Ronda 8: la lista se lee entera; un cuarto departamento metido entre dos
    # elementos («junto con …») se colaba porque `finditer` se lo saltaba.
    txt("T2.3r8: un cuarto departamento metido en la lista de los tres más bajos", "ensamblador",
        _MEN, _MEN.replace('_DS["menores"]])', '_DS["menores"]]).replace(" y ", " junto con Caquetá y ", 1)'))

    def _empata_cuarto_bajo(o):
        v = o["desercion"]["valor"]
        orden = sorted(range(len(v)), key=v.__getitem__)
        v[orden[3]] = v[orden[2]]
    obj("T2.3r7: el cuarto valor más bajo del mapa empata con el tercero", "mapas", _empata_cuarto_bajo)
    obj("T2.3r7: el mapa de la deserción declara un departamento de más", "mapas",
        lambda o: o["desercion"].__setitem__("n", o["desercion"]["n"] + 1))
    obj("T2.3b: las sedes de fuera del Distrito no cuadran por tercio", "datos",
        lambda o: o["visto"]["bogota"]["fuera_dc"].__setitem__(1, 0))
    # --- R3 · T3.2: la notación (D6), contra el documento ensamblado -----
    # Una inyección por guarda de `guardas_de_notacion()`, cada una con el
    # mensaje que tiene que salir (abajo, en ESPERA): la del eje y la del
    # género entran por el ensamblador; las del glosario, por el JSON.
    _MORAN_W = r"centrados y la matriz de pesos \\(\\mathbf{{W}}\\)"
    txt("T3.2: la matriz de pesos vuelve a escribirse sin negrita", "ensamblador",
        _MORAN_W, r"centrados y la matriz de pesos \\(W\\)")
    # R3 · T3.3 añadió dos \mathbf{W} a la prosa (el panel de E[I] del módulo 3):
    # la inyección los quita también, o la guarda los encontraría y no se dispararía.
    txt("T3.2: la prosa deja de escribir la matriz de pesos en negrita", "ensamblador",
        _MORAN_W, r"centrados y la matriz de pesos \\(\\mathbf{{M}}\\)",
        r"con cualquier \\(\\mathbf{{W}}\\)", r"con cualquier \\(\\mathbf{{M}}\\)",
        r"ni de \\(\\mathbf{{W}}\\) ni del dato", r"ni de \\(\\mathbf{{M}}\\) ni del dato")
    txt("T3.2: el eje del variograma vuelve a decir «rezago»", "ensamblador",
        "text: 'clase de distancia (pasos de retícula)'", "text: 'rezago (pasos de retícula)'")
    txt("T3.2: vuelve «el I de Moran»", "ensamblador",
        "se mueve con ellas. La I de Moran pasa de", "se mueve con ellas. El I de Moran pasa de")
    obj("T3.2: el glosario pierde la fila de λ̂", "datos",
        lambda o: o["glosario"].__setitem__(
            "filas", [f for f in o["glosario"]["filas"] if f["simbolo"] != "\\hat{\\lambda}"]))
    obj("T3.2: el glosario pierde la sigla CSR", "datos",
        lambda o: o["glosario"].__setitem__(
            "filas", [f for f in o["glosario"]["filas"] if f["simbolo"] != "\\text{CSR}"]))
    obj("T3.2: la fila de ρ vuelve a ser solo el SAR", "datos",
        lambda o: next(f for f in o["glosario"]["filas"] if f["simbolo"] == "\\rho").__setitem__(
            "nombre", "Coeficiente de retardo espacial (SAR)"))
    obj("T3.2: la fila del rezago espacial vuelve a «Wy»", "datos",
        lambda o: next(f for f in o["glosario"]["filas"] if f["simbolo"] == "\\mathbf{W}y").__setitem__(
            "simbolo", "Wy"))
    # Ronda 2 de T3.2, tras la verificación independiente: los defectos que
    # se colaban. La matriz W justo después de «ventana» (la excepción miraba
    # la palabra y no el papel del símbolo), «el I» sin «de Moran» detrás, y la
    # fila de ρ que dice «correlación» para negarla.
    txt("T3.2r2: la matriz de pesos W, justo después de «ventana»", "ensamblador",
        "sin sedes. Elegir ventana es elegir qué región se describe. El capítulo 4",
        "sin sedes. Elegir ventana es elegir qué región se describe. En los datos de área, la matriz de "
        "pesos \\\\(W\\\\) declara quién es vecino. El capítulo 4")
    txt("T3.2r2: «este I de Moran»", "ensamblador",
        "se mueve con ellas. La I de Moran pasa de", "se mueve con ellas. Este I de Moran pasa de")
    txt("T3.2r2: «el I departamental»", "ensamblador",
        "Si la I departamental", "Si el I departamental")
    obj("T3.2r2: la fila de ρ dice «correlación» para negarla", "datos",
        lambda o: next(f for f in o["glosario"]["filas"] if f["simbolo"] == "\\rho").__setitem__(
            "nombre", "Coeficiente de retardo espacial (SAR), que no es una correlación"))
    # --- R3 · T3.3: los paneles de deducción y la ergodicidad --------------
    # Una inyección por guarda de `guardas_de_t33()`, con su mensaje en ESPERA.
    txt("T3.3: el panel de la ergodicidad deja de arrancar oculto", "ensamblador",
        'id="der-ergodicidad" hidden>', 'id="der-ergodicidad">')
    txt("T3.3: el botón del panel de E[s²] nombra otro id", "ensamblador",
        'aria-controls="der-s2-esperada"', 'aria-controls="der-s2"')
    txt("T3.3: el panel de Clark-Evans acaba sin su valor p", "ensamblador",
        "<strong>{n(pc['japanesepines']['ce_p'])}</strong>.</p>", "<strong>grande</strong>.</p>")
    txt("T3.3: el módulo 6 deja de decir «ergodicidad»", "ensamblador",
        "<li><strong>Ergodicidad:</strong>", "<li><strong>Convergencia:</strong>",
        "estimar; la ergodicidad, que una sola", "estimar; la convergencia, que una sola",
        "ergodicidad con un solo mapa exige", "convergencia con un solo mapa exige",
        "No es un fallo de ergodicidad:", "No es un fallo de convergencia:",
        "y sin ergodicidad la repetición", "y sin convergencia la repetición")
    txt("T3.3: las células pasan a rotularse «Agregado»", "ensamblador",
        "<td>Regular</td></tr>", "<td>Agregado</td></tr>")
    obj("T3.3: con Donnelly el p de los pinos baja", "datos",
        lambda o: o["puntual_canonico"]["japanesepines"].__setitem__("ce_p_donnelly", 0.2))
    obj("T3.3: la sd medida se aparta de la exacta más que el ruido", "datos",
        lambda o: o["una_realizacion"].__setitem__("sd_medida_a_emc", 4.5))
    obj("T3.3: al rellenar, la sd de la media se aleja de su límite", "datos",
        lambda o: o["una_realizacion"]["ergodicidad"].__setitem__("sd_media_relleno_ultima", 0.46))
    obj("T3.3: la ergodicidad apunta a otra fila del techo", "datos",
        lambda o: o["una_realizacion"]["ergodicidad"].__setitem__("k_ultima", 32))
    # Ronda 2 (🟡 8 de la verificación): una cifra cambiada de sitio en el texto.
    # Son los defectos que la verificación coló, con la letra que los dibuja.
    txt("T3.3r2 A: la z de las secuoyas en la tabla es la de Donnelly", "ensamblador",
        "<td>{n(pc['redwood']['ce_z'])}</td>", "<td>{n(pc['redwood']['ce_z_donnelly'])}</td>")
    txt("T3.3r2 B: el límite del relleno y el valor con 4 096, intercambiados", "ensamblador",
        r"= {n(erg['sd_media_relleno_limite'])}\\): con", r"= {n(erg['sd_media_relleno_ultima'])}\\): con",
        "ya vale {n(erg['sd_media_relleno_ultima'])},", "ya vale {n(erg['sd_media_relleno_limite'])},")
    txt("T3.3r2 E: el cierre de E[I] dice −1/(n′ − 1)", "ensamblador",
        r"\\(-n'/(n(n-1))\\), que es lo que dice", r"\\(-1/(n'-1)\\), que es lo que dice")
    txt("T3.3r2 G: la nota del borde da el p sin corregir como el de Donnelly", "ensamblador",
        "{n(pc['japanesepines']['ce_p_donnelly'])}, mientras los valores p",
        "{n(pc['japanesepines']['ce_p'])}, mientras los valores p")
    txt("T3.3r2 H: la definición cita la sd de la ampliación", "ensamblador",
        "{n(ur['sd_de_las_medias'])}, porque la región es finita",
        "{n(erg['sd_media_ampliacion_ultima'])}, porque la región es finita")
    txt("T3.3r2 J: el pie de la tabla dice Donnelly", "ensamblador",
        "sin corrección de borde, con la", "con la corrección de Donnelly, con la")
    txt("T3.3r2 K: el cierre de E[s²] da la esperada como media de las réplicas", "ensamblador",
        "réplicas es {n(r4['s2_medida'])}. Cuanto menor", "réplicas es {n(r4['s2_esperada'])}. Cuanto menor")
    # --- R3 · T3.4: la crónica de producción y las duraciones medidas ------
    # Una inyección por guarda de `guardas_de_t34()`, y la de la crónica por
    # cada palabra que vigila y por cada superficie que lee (prosa y quiz).
    txt("T3.4: vuelve «el auditor» a la prosa del módulo 6", "ensamblador",
        "<strong>Cuadrarlas es parte del método:</strong>",
        "<strong>El auditor del capítulo lo comprueba:</strong>")
    txt("T3.4: vuelve «el JSON» a la prosa del módulo 2", "ensamblador",
        "los calcula <code>classInt</code> en R, y son una decisión",
        "los calcula <code>classInt</code> en R y viajan en el JSON, y son una decisión")
    txt("T3.4: vuelve «el generador» a la retroalimentación del quiz", "ensamblador",
        "cambia es el reparto, y con él la pregunta. Módulo 10.' }",
        "cambia es el reparto, y el generador lo comprueba. Módulo 10.' }")
    # Ronda 2 de la verificación: un agujero, una inyección.
    txt("T3.4r2 V-04: «Auditor» con mayúscula, a principio de frase", "ensamblador",
        "<strong>Cuadrarlas es parte del método:</strong>",
        "Auditor aparte. <strong>Cuadrarlas es parte del método:</strong>")
    txt("T3.4r2 V-05: el JSON en el aria-label de un lienzo", "ensamblador",
        'aria-label="Histograma del porcentaje de muertes',
        'aria-label="Histograma, leído del json, del porcentaje de muertes')
    txt("T3.4r2 V-09: «El ensamblado se detiene»", "ensamblador",
        "<strong>Cuadrarlas es parte del método:</strong>",
        "El ensamblado se detiene si no cuadran. <strong>Cuadrarlas es parte del método:</strong>")
    txt("T3.4r2 V-09: «La auditoría del capítulo»", "ensamblador",
        "<strong>Cuadrarlas es parte del método:</strong>",
        "La auditoría del capítulo lo comprueba. <strong>Cuadrarlas es parte del método:</strong>")
    txt("T3.4r2 V-09: «En la versión anterior»", "ensamblador",
        "<strong>Cuadrarlas es parte del método:</strong>",
        "En la versión anterior de este módulo eran otras. <strong>Cuadrarlas es parte del método:</strong>")
    txt("T3.4: la duración del módulo 5 se aleja de su medida", "ensamblador",
        '("Tamaño de muestra efectivo", "14 min")', '("Tamaño de muestra efectivo", "8 min")')
    txt("T3.4: la barra pierde la duración de un módulo", "ensamblador",
        '    ("Anatomía de un objeto sf", "6 min"),\n', "")
    txt("T3.4: el cuestionario del módulo 12 deja de poderse medir", "ensamblador",
        "    AUTOEVALUACIONES['cap1'] = [", "    AUTOEVALUACIONES['cap1-final'] = [")
    # --- R5 · T5.1: las dos autoevaluaciones ---------------------------------
    # Una inyección por guarda de `guardas_del_quiz()`, con el mensaje que
    # TIENE que salir (abajo, en ESPERA). Las de la ronda 2 llevan su V-nn: son
    # los defectos que la verificación dejó pasar.
    T51 = []

    def t51(nombre, mensaje, *pares):
        txt("T5.1: " + nombre, "ensamblador", *pares)
        T51.append(("T5.1: " + nombre, mensaje))

    t51("la autoevaluación se queda sin pregunta del módulo 8", "no tiene pregunta del módulo 8",
        "tipo: 'opcion', modulo: 8,", "tipo: 'opcion', modulo: 9,")
    t51("la entradilla vuelve a prometer los once módulos", "la entradilla del módulo 12 no dice la verdad",
        "Diez preguntas, una por cada uno de los diez primeros módulos.",
        "Diez preguntas sobre los once módulos anteriores.")
    t51("la entradilla dice «una por módulo» con un módulo repetido", "la entradilla del módulo 12 no dice la verdad",
        "Diez preguntas, una por cada uno de los diez primeros módulos.",
        "Diez preguntas, una por cada uno de los nueve primeros módulos.",
        '(10, "huecos entre estaciones", "se parecen a los de la muestra")',
        '(9, "sin vecinos", "se parecen a los de la muestra")',
        "tipo: 'opcion', modulo: 10,\n        pregunta: 'Con las estaciones del IDEAM",
        "tipo: 'opcion', modulo: 9,\n        pregunta: 'Con las estaciones del IDEAM")
    t51("el módulo 12 vuelve a anunciar ocho preguntas", "anuncia «8 preguntas»",
        "<p>Diez preguntas de los cuatro tipos.", "<p>Ocho preguntas de los cuatro tipos.")
    t51("la diagnóstica anuncia diez preguntas", "anuncia «10 preguntas»",
        "<strong>Ocho preguntas, sin nota.</strong>", "<strong>Diez preguntas, sin nota.</strong>")
    t51("el módulo 12 deja de decir cuántas preguntas hay", "no dice cuántas preguntas tiene",
        "<p>Diez preguntas de los cuatro tipos.", "<p>Preguntas de los cuatro tipos.",
        "Diez preguntas, una por cada uno de los diez primeros módulos.",
        "Va una por cada uno de los diez primeros módulos.")
    t51("el cuestionario del módulo 12 pierde su entradilla", "no encuentro la entradilla",
        '<p class="text-sm" style="margin-bottom:0;">Diez preguntas, una por cada uno de los diez primeros módulos.</p>',
        '<span class="text-sm">Diez preguntas, una por cada uno de los diez primeros módulos.</span>')
    t51("V-15: «de los tres tipos» con cuatro en uso", "«de los 3 tipos»",
        "<p>Diez preguntas de los cuatro tipos.", "<p>Diez preguntas de los tres tipos.")
    t51("la correcta vuelve a ser la más larga por mucho", "delata por su longitud",
        "{ texto: 'Saldrá mejor del que el modelo tendrá en una zona sin medir.',",
        "{ texto: 'El desempeño estimado saldrá mejor del que el modelo tendrá en una zona donde no se ha medido.',")
    t51("la correcta se queda mucho más corta que las demás", "delata por su longitud",
        "{ texto: 'gstat: el pH existe en todo punto de la finca, y se predice con variograma y kriging.'", "{ texto: 'gstat: es geoestadístico.'")
    t51("una pregunta se queda sin opción correcta", "no tiene opciones correctas e incorrectas",
        "{ texto: 'gstat: el pH existe en todo punto de la finca, y se predice con variograma y kriging.', correcta: true,", "{ texto: 'gstat: el pH existe en todo punto de la finca, y se predice con variograma y kriging.', correcta: false,")
    t51("V-04: la correcta es la más larga en tres de siete, cada una dentro de su ±25 %",
        "es la opción más larga en 3 de las 7",
        "{ texto: 'Que no se puede atribuir el final del brote a la retirada.', correcta: true,",
        "{ texto: 'Que no se puede atribuir el final del brote a la retirada del mango, sin más.', correcta: true,",
        "{ texto: 'El e.e. ingenuo no ve la correlación y subestima más al crecer phi.',",
        "{ texto: 'El e.e. ingenuo no ve la correlación y subestima cada vez más al crecer phi.',")
    t51("V-04: la correcta es la más corta en tres de siete", "es la opción más corta en 3 de las 7",
        "{ texto: 'gstat: el pH existe en todo punto de la finca, y se predice con variograma y kriging.'", "{ texto: 'gstat: el pH existe en todo punto, y se predice con variograma y kriging.'",
        "{ texto: 'La aleatoria: prueba en sitios con estaciones de entrenamiento cerca.', correcta: true,",
        "{ texto: 'La aleatoria: prueba con estaciones de entrenamiento cerca.', correcta: true,")
    t51("V-06: la baraja se queda con la primera semilla", "la correcta cae en la",
        'SEMILLA_CONOCIDA = "cap1-r5-436"', "SEMILLA_CONOCIDA = None",
        "        if not posiciones_cargadas(preguntas_del_quiz(candidato)[0]):", "        if True:")
    t51("R-03: la baraja deja la misma letra correcta en todas las de varias respuestas",
        "preguntas de varias respuestas: marcarla siempre",
        'SEMILLA_CONOCIDA = "cap1-r5-436"', "SEMILLA_CONOCIDA = None",
        "        if not posiciones_cargadas(preguntas_del_quiz(candidato)[0]):",
        "        if not [x for x in posiciones_cargadas(preguntas_del_quiz(candidato)[0]) if 'varias' not in x]:")
    t51("V-06: ninguna semilla de las que se prueban reparte las letras", "semillas de la baraja reparte",
        'SEMILLA_CONOCIDA = "cap1-r5-436"', "SEMILLA_CONOCIDA = None",
        "BARAJAS_QUE_SE_PRUEBAN = 500", "BARAJAS_QUE_SE_PRUEBAN = 1")
    t51("H2: la retro de la falsa de un V/F repite la de la correcta", "sus dos retro comparten",
        "trae sus convenios, y dos convenios distintos dan cifras distintas sin que ninguno falle. '",
        "trae sus convenios. Ante una diferencia, la primera pregunta es «¿estamos midiendo lo mismo?», no «¿cuál está mal?». '")
    # La falsa y un `retroAcierto` de la pregunta mandan al 3; la correcta, al 9.
    # Antes de H5 la guarda veía 3:1 y 9:1 (empate, limpio); leyendo el
    # `retroAcierto`, que en un V/F se lee siempre, ve 3:2.
    t51("H5: en un V/F el retroAcierto manda a otro módulo", "manda sobre todo al módulo 3",
        "sin que ninguno falle. '\n              + 'Módulo 9.' }",
        "sin que ninguno falle. '\n              + 'Módulo 3.' }",
        "pista: 'Piensa en si los dos están respondiendo exactamente a la misma pregunta.',",
        "pista: 'Piensa en si los dos están respondiendo exactamente a la misma pregunta.', retroAcierto: 'Módulo 3.',")
    t51("un V/F vuelve a llevar la razón pegada", "no ofrece «Verdadero» y «Falso» a secas",
        "{ texto: 'Falso', correcta: true,",
        "{ texto: 'Falso: pueden estar midiendo cosas distintas', correcta: true,")
    t51("ningún V/F verdadero lleva un absoluto", "ningún V/F verdadero lleva un absoluto",
        "covarianza exige siempre algún supuesto adicional.", "covarianza exige algún supuesto adicional.")
    t51("el V/F falso vuelve a llevar un absoluto", "ningún V/F falso va sin absoluto",
        "+ 'uno de los dos tiene un error.',", "+ 'uno de los dos tiene necesariamente un error.',")
    t51("la pregunta de los tipos vuelve a mandar al módulo 1", "«módulos por repasar» apuntaría mal",
        "tipo: 'opcion', modulo: 2,\n        pregunta: 'Tienes las coordenadas",
        "tipo: 'opcion', modulo: 1,\n        pregunta: 'Tienes las coordenadas")
    t51("una pregunta remite a un módulo que no trata su tema", "que no trata «huecos entre estaciones»",
        '(10, "huecos entre estaciones", ', '(9, "huecos entre estaciones", ',
        "tipo: 'opcion', modulo: 10,\n        pregunta: 'Con las estaciones del IDEAM",
        "tipo: 'opcion', modulo: 9,\n        pregunta: 'Con las estaciones del IDEAM")
    t51("una pregunta deja de hablar del tema que tiene declarado", "hablan ya de «terra»",
        '(8, "gstat", ', '(8, "terra", ')
    t51("V-13: el tema solo sobrevive en una retroalimentación", "hablan ya de «sin vecinos»",
        "{ texto: 'spdep y esda cuentan distinto las unidades sin vecinos al calcular la I de Moran.',",
        "{ texto: 'spdep y esda cuentan distinto las unidades aisladas al calcular la I de Moran.',")
    t51("V-13: el enunciado cambia de caso y la clave se queda", "ya no dice «pH del suelo»",
        "pregunta: 'Se midió el pH del suelo en varios puntos de una finca y se quiere un mapa del pH en toda '\n"
        "          + 'la finca. ¿Qué paquete del curso resuelve esa pregunta, y por qué?',",
        "pregunta: 'Se tiene la deserción de cada municipio y se quiere saber si los municipios vecinos se '\n"
        "          + 'parecen. ¿Qué paquete del curso resuelve esa pregunta, y por qué?',")
    t51("una pregunta sin tema declarado", "TEMAS_QUIZ declara el tema de 9",
        '        (9, "sin vecinos", "discrepancias declaradas"),\n'
        '        (10, "huecos entre estaciones", "se parecen a los de la muestra")],',
        '        (9, "sin vecinos", "discrepancias declaradas")],')
    t51("TEMAS_QUIZ y `modulo:` dejan de coincidir", "TEMAS_QUIZ la pone en el módulo 6",
        '(7, "departamentos", ', '(6, "departamentos", ')
    t51("lo que se lee al fallar deja de mandar a un módulo", "manda repasar un módulo",
        "+ 'llega a doblarse. Módulo 5.'", "+ 'llega a doblarse.'")
    t51("una opción que la guarda de longitudes no sabe medir", "no sabe evaluar la opción",
        "{ texto: 'Alrededor de ' + miles1(D1.n_efectivo.caso_quiz.n), correcta: false,",
        "{ texto: 'Alrededor de ' + String(D1.n_efectivo.caso_quiz.n), correcta: false,")
    obj("T5.1: el n_eff de la pregunta del módulo 5 deja de ser el de su fórmula", "datos",
        lambda o: ne5(o)["rejilla"][5]["n_eff"].__setitem__(3, 30.0))
    T51.append(("T5.1: el n_eff de la pregunta del módulo 5 deja de ser el de su fórmula", "las cifras ya no casan"))
    obj("T5.1: ampliar deja de bajar la desviación típica de la media", "datos",
        lambda o: o["una_realizacion"]["ergodicidad"].__setitem__("sd_media_ampliacion_ultima", 0.43))
    T51.append(("T5.1: ampliar deja de bajar la desviación típica de la media",
                "`una_realizacion.ergodicidad` ya no lo sostiene"))
    for _nombre, _mensaje in T51:
        ESPERA[_nombre] = _mensaje
    # --- R3 · T3.5: el extracto que viaja y el recuadro del entorno ----------
    # Una inyección por guarda de `guardas_de_t35()` y por cada paro de
    # `completa_entorno()`, con el mensaje que TIENE que salir.
    txt("T3.5: el módulo 4 vuelve a carga_municipios()", "ensamblador",
        '"""library(sf)\n\nmun &lt;- st_read("entrega/datos/cap1_municipios.gpkg", quiet = TRUE)\nok  &lt;-',
        '"""source("precalculo/fuentes.R")\n\nmun &lt;- carga_municipios()\nok  &lt;-')
    txt("T3.5: la guarda de rutas se queda sin sujeto", "ensamblador",
        "_RUTA_DATOS = re.compile(r'entrega/datos/", "_RUTA_DATOS = re.compile(r'entrega/datoz/")
    txt("T3.5: un bloque lee un archivo que no está en el extracto", "ensamblador",
        'est = gpd.read_file("entrega/datos/taller1_estaciones.gpkg")',
        'est = gpd.read_file("entrega/datos/taller1_estaciones_bis.gpkg")')
    obj("T3.5: el extracto cambia de tamaño sin regenerar el capítulo", "datos",
        lambda o: o["extracto"]["snow"].__setitem__("bytes", o["extracto"]["snow"]["bytes"] + 1))
    obj("T3.5: un archivo del extracto cae en el .gitignore", "datos",
        lambda o: o["extracto"]["reina"].__setitem__("ruta", "datos/procesado/municipios_llave.csv"))
    txt("T3.5: el módulo 9 lleva dos notas de descarga", "ensamblador",
        '"trae <code>sf</code>.", varios=False) + tabs(',
        '"trae <code>sf</code>.", varios=False) + nota_datos("Otra nota.") + tabs(')
    txt("T3.5: el módulo 9 pierde su nota de descarga", "ensamblador",
        '""" + nota_datos(\n    f"La pestaña de Python lee {enlace_datos(\'nc\')}, el del módulo 2; la de R, el '
        '<code>nc.shp</code> que "\n    "trae <code>sf</code>.", varios=False) + tabs(',
        '""" + tabs(')
    txt("T3.5: la nota del módulo 10 queda detrás de un bloque", "ensamblador",
        '""" + nota_datos(\n    f"Los dos bloques leen {enlace_datos(\'estaciones\')}, el del módulo 3',
        '""" + tabs("x", "1", "2") + nota_datos(\n    f"Los dos bloques leen {enlace_datos(\'estaciones\')}, el del módulo 3')
    txt("T3.5: el recuadro del entorno se queda sin rellenar", "ensamblador",
        "    doc = completa_entorno(doc)\n", "")
    txt("T3.5: el recuadro del entorno pierde su prueba", "ensamblador",
        ' + tabs("La prueba del entorno, en R y en Python", R_HUMO, PY_HUMO)', "")
    txt("T3.5: la prueba de R no carga un paquete que se manda instalar", "ensamblador",
        "library(spatstat.data); library(sp); library(spdep)", "library(sp); library(spdep)")
    txt("T3.5: la prueba de Python no importa un módulo que se manda instalar", "ensamblador",
        "import geopandas as gpd, shapely, pandas, numpy, scipy, libpysal\n",
        "import geopandas as gpd, shapely, pandas, numpy, scipy\n")
    obj("T3.5: el ejercicio 4 vuelve a carga_municipios()", "soluciones",
        lambda o: o["e4"].__setitem__("enunciado", o["e4"]["enunciado"] + " Con carga_municipios()."))
    txt("T3.5: un bloque importa un módulo sin nombre de pip", "ensamblador",
        "import geopandas as gpd, numpy as np, libpysal\n",
        "import geopandas as gpd, numpy as np, libpysal, modulo_raro\n")
    txt("T3.5: el ejercicio 2 pierde el enlace de descarga", "ensamblador",
        "{ejercicio(2, S['e2'], datos=E2_DATOS, codigo=E2_CODIGO)}",
        "{ejercicio(2, S['e2'], codigo=E2_CODIGO)}")
    # R5 · T5.2: la nota que se quita es la del módulo 7 y el archivo, la vecindad
    # de reina, que solo enlaza ese módulo. Hasta aquí era la del módulo 1 y
    # cap1_snow.csv, que desde T5.2 enlaza también el ejercicio 1: la inyección
    # se había quedado sin sujeto.
    txt("T3.5: un archivo del recuadro no lo enlaza ningún módulo", "ensamblador",
        """ + nota_datos(\n    f"La pestaña de Python del primer bloque lee {enlace_datos('nc')}, el del módulo 2.""",
        """ + (lambda *a, **k: "")(\n    f"La pestaña de Python del primer bloque lee {enlace_datos('nc')}, el del módulo 2.""")
    # Ronda 2 de T3.5: la licencia y los diez 🟡 de la verificación.
    txt("T3.5r2: el recuadro pierde la licencia del extracto", "ensamblador",
        "{LICENCIA_EXTRACTO}, con la atribución de sus", "se publican, con la atribución de sus")
    txt("T3.5r2: la frase de la licencia olvida al ICFES", "ensamblador",
        "los resultados de Saber 11, del <strong>ICFES</strong> (CC BY-SA 4.0); y los", "y los")
    txt("T3.5r2 V-02: el M10 lee de datos/, fuera de procesado", "ensamblador",
        'estac &lt;- st_read("entrega/datos/taller1_estaciones.gpkg", quiet = TRUE)',
        'estac &lt;- st_read("datos/unidades.gpkg", quiet = TRUE)')
    txt("T3.5r2 V-03: la nota del M9 enlaza otro archivo", "ensamblador",
        "f\"La pestaña de Python lee {enlace_datos('nc')}, el del módulo 2; la de R",
        "f\"La pestaña de Python lee {enlace_datos('snow')}, el del módulo 2; la de R")
    txt("T3.5r2 V-07: un bloque carga un paquete con require()", "ensamblador",
        "n_eff &lt;- function(n, rho) n / (1 + (n - 1) * rho)",
        "require(spatstat.explore)\nn_eff &lt;- function(n, rho) n / (1 + (n - 1) * rho)")
    txt("T3.5r2 V-07: un bloque carga un paquete por nombre calculado", "ensamblador",
        "n_eff &lt;- function(n, rho) n / (1 + (n - 1) * rho)",
        "library(p, character.only = TRUE)\nn_eff &lt;- function(n, rho) n / (1 + (n - 1) * rho)")
    txt("T3.5r2 V-06: un comentario del recuadro no cabe en el teléfono", "ensamblador",
        "# Windows y macOS:\ninstall.packages(paq,",
        "# Windows y macOS, con los binarios de CRAN:\ninstall.packages(paq,")
    # Corrección de la ronda 2: la CC BY-SA solo para los dos archivos de los
    # municipios; los cuatro de paquetes de R, con la licencia de su paquete.
    txt("T3.5r2: la CC BY-SA vuelve a cubrir todos los cap1_*", "ensamblador",
        "Los dos archivos de los municipios, <code>cap1_municipios.gpkg</code> y\n"
        "          <code>cap1_municipios_reina.gal</code>, {LICENCIA_EXTRACTO}",
        "Los archivos <code>cap1_*</code> de esta lista {LICENCIA_EXTRACTO}")
    txt("T3.5r2: los archivos de los paquetes pierden su licencia", "ensamblador",
        "licencia que declara el paquete del que salen: {LICENCIAS_PAQUETES_TXT}.",
        "licencia que declara el paquete del que salen.")
    for _nombre, _mensaje in (
            ("T3.5r2: la CC BY-SA vuelve a cubrir todos los cap1_*", "cubre archivos de paquetes de R"),
            ("T3.5r2: los archivos de los paquetes pierden su licencia", "no lleva la licencia de"),
            ("T3.5r2: el recuadro pierde la licencia del extracto", "no está una sola vez, en el recuadro"),
            ("T3.5r2: la frase de la licencia olvida al ICFES", "no nombra «ICFES»"),
            ("T3.5r2 V-02: el M10 lee de datos/, fuera de procesado", "que no viaja al sitio"),
            ("T3.5r2 V-03: la nota del M9 enlaza otro archivo", "no enlaza entrega/datos/cap1_nc.gpkg"),
            ("T3.5r2 V-07: un bloque carga un paquete con require()", "la prueba del entorno no carga"),
            ("T3.5r2 V-07: un bloque carga un paquete por nombre calculado", "nombre calculado"),
            ("T3.5r2 V-06: un comentario del recuadro no cabe en el teléfono", "en el teléfono se desplazan"),
            ("R4: las estaciones con más territorio dejan de ser las bajas", "`diseno_modelo.mayores` ya no lo sostiene"),
            ("R4: spatstat pasa a necesitar sf", "`ecosistema` ya no lo sostiene"),
            ("R4r3: las estaciones bajas dejan de estar submuestreadas", "`diseno_modelo.bajas` ya no lo sostiene"),
            ("R4: el precálculo deja de publicar la licencia de un archivo del extracto",
             "no trae los cuatro archivos del extracto"),
    ):
        ESPERA[_nombre] = _mensaje
    for _nombre, _mensaje in (
            ("T3.5: el módulo 4 vuelve a carga_municipios()", "que no viaja al sitio"),
            ("T3.5: la guarda de rutas se queda sin sujeto", "ningún bloque lee el extracto"),
            ("T3.5: un bloque lee un archivo que no está en el extracto", "que no está en el extracto"),
            ("T3.5: el extracto cambia de tamaño sin regenerar el capítulo", "el extracto cambió sin regenerar"),
            ("T3.5: un archivo del extracto cae en el .gitignore", "está en el .gitignore"),
            ("T3.5: el módulo 9 lleva dos notas de descarga", "va una por módulo"),
            ("T3.5: el módulo 9 pierde su nota de descarga", "no lleva su nota de descarga"),
            ("T3.5: la nota del módulo 10 queda detrás de un bloque", "va detrás de su primer bloque"),
            ("T3.5: el recuadro del entorno se queda sin rellenar", "sin rellenar"),
            ("T3.5: el recuadro del entorno pierde su prueba", "no lleva su prueba"),
            ("T3.5: la prueba de R no carga un paquete que se manda instalar", "la prueba del entorno no carga"),
            ("T3.5: la prueba de Python no importa un módulo que se manda instalar", "no importa"),
            ("T3.5: el ejercicio 4 vuelve a carga_municipios()", "no lee el archivo de municipios"),
            ("T3.5: un bloque importa un módulo sin nombre de pip", "no tienen nombre de pip"),
            ("T3.5: un archivo del recuadro no lo enlaza ningún módulo", "ningún módulo enlaza"),
            ("T3.5: el ejercicio 2 pierde el enlace de descarga", "no enlaza la descarga de su archivo"),
    ):
        ESPERA[_nombre] = _mensaje
    for _nombre, _mensaje in (
            ("T3.4: vuelve «el auditor» a la prosa del módulo 6", "crónica de producción en lo que lee"),
            ("T3.4: vuelve «el JSON» a la prosa del módulo 2", "crónica de producción en lo que lee"),
            ("T3.4: vuelve «el generador» a la retroalimentación del quiz", "crónica de producción en lo que lee"),
            ("T3.4: la duración del módulo 5 se aleja de su medida", "se sale de ±15 % de la medida"),
            ("T3.4: la barra pierde la duración de un módulo", "la barra declara 11 duraciones"),
            ("T3.4: el cuestionario del módulo 12 deja de poderse medir", "no se pueden medir las duraciones"),
            ("T3.4r2 V-04: «Auditor» con mayúscula, a principio de frase", "crónica de producción en lo que lee"),
            ("T3.4r2 V-05: el JSON en el aria-label de un lienzo", "crónica de producción en lo que lee"),
            ("T3.4r2 V-09: «El ensamblado se detiene»", "crónica de producción en lo que lee"),
            ("T3.4r2 V-09: «La auditoría del capítulo»", "crónica de producción en lo que lee"),
            ("T3.4r2 V-09: «En la versión anterior»", "crónica de producción en lo que lee"),
    ):
        ESPERA[_nombre] = _mensaje
    for _nombre, _mensaje in (
            ("T2.3: el título de Bogotá se copia con Object.assign y se congela", "no siguen a su mando"),
            ("T2.3b: las tres frases del borde de Bogotá, en orden invertido", "no dicen el borde o la cuenta"),
            ("T2.3b: «entra / no entra» cruzado entre perímetro y Distrito", "no dicen el borde o la cuenta"),
            ("T2.3b: la respuesta de Carolina del Norte, la de los puntuales", "no es la de su tipo de dato"),
            ("T2.3b: la clase se lee con los cortes de la siguiente", "no dan el valor o la clase"),
            ("T2.3b: el título del perímetro urbano con las sedes del Distrito", "el título no da las sedes"),
            ("T2.3b: el zinc del punto vecino", "no dan el zinc"),
            ("T2.3b: el título de los pinos con la intensidad de la otra ventana", "no da el área y la intensidad de ese borde"),
            ("T2.3b: Snow lee la bomba con los niveles corridos", "no dan la bomba"),
            ("T2.3b: la prosa da al rectángulo de los pinos el área de la ventana", "la prosa no da el área"),
            ("T2.3b: Bogotá rotula su rectángulo como ventana", "se rotula como ventana"),
            ("T2.3b: los pinos rotulan su rectángulo como ventana", "se rotula como ventana"),
            ("T2.3b: la respuesta de los pinos deja de decir por qué el rectángulo no vale", "no dice por qué el rectángulo"),
            ("T2.3b: la lectura de Bogotá vuelve a escribir «de el»", "«de el»"),
            ("T2.3b: los siete mapas vuelven a la etiqueta del motor", "la etiqueta accesible no es"),
            ("T2.3c: el documento ya no se ejecuta entero (un error al cargar)", "no se ejecuta entero en Node"),
            ("T2.3c: Node devuelve algo que no es JSON", "no se pudo ejecutar el documento en Node"),
            ("T2.3c: Node no devuelve las lecturas", "Node no devolvió las lecturas"),
            ("T2.3c: la lectura se deja la última unidad de cada mapa", "la lectura no cubre"),
            ("T2.3c: el borde puesto que sí es ventana deja de rotularse así", "el borde puesto no se rotula como ventana"),
            ("T2.3c: la temperatura de la lectura con dos decimales", "no dan la temperatura de su estación"),
            ("T2.3c: la etiqueta de Carolina del Norte arrastra la leyenda", "arrastra la palabra de la leyenda"),
            ("T2.3c: la deserción alta, en el norte y el occidente (etiqueta y descripción)", "sitúa los valores más altos"),
            ("T2.3c: la clase más oscura en otro número de zonas", "la etiqueta no reparte la clase más alta"),
            ("T2.3d: el reparto de la clase más oscura, con las zonas al revés", "el reparto de la clase más oscura"),
            ("T2.3d: las cálidas de la descripción con el número de las frías", "el número de las más cálidas"),
            ("T2.3d: el perímetro urbano acaba «al sur» del corte", "del otro lado del corte"),
            ("T2.3d: las frías, donde se concentran las de menor altitud", "de las estaciones extremas"),
            ("T2.3d: la temperatura «sube» con la altura", "con la altura, como dice R"),
            ("T2.3d: las estaciones altas del centro con la cifra de otra zona", "de las estaciones extremas"),
            ("T2.3c: el IDEAM dice «las más cálidas»", "las estaciones extremas"),
            ("T2.3c: la respuesta de Bogotá: el rectángulo cabe en el Distrito", "la respuesta no dice que el rectángulo se sale"),
            ("T2.3c: la respuesta de los pinos: λ̂ más bajo", "da un λ̂ más alto"),
            ("T2.3c: la pregunta deja de controlar su respuesta", "no controla su respuesta"),
            ("T2.3c: la lectura de los pinos con x e y cambiadas", "no dan las coordenadas de su pino"),
            ("T2.3c: el zinc alto en el borde sureste", "pone el zinc alto en el borde"),
            ("T2.3c: los tercios dicen «todas dentro del Distrito» siempre", "la descripción de los tercios"),
            ("T2.3c: las cálidas de la descripción se quedan sin su última zona", "no reparte las más cálidas"),
            ("T2.3b: el perímetro urbano baja del corte de los tercios", "ya no cabe en el tercio norte"),
            ("T2.3b: las sedes de fuera del Distrito no cuadran por tercio", "no cuadran con las del dato"),
            ("T2.3r6: los tres valores más altos, con los tres más bajos", "los tres más altos del mapa de R son"),
            ("T2.3r6: la temperatura va del máximo al mínimo", "y el mapa de R va de"),
            ("T2.3r6: los colores de la temperatura, cruzados", "y el mapa de R va de"),
            ("T2.3r6: R dice que cabe y el margen es negativo", "m, negativo"),
            ("T2.3r6: la frase de Bogotá deja de decir si el perímetro cabe en el tercio", "no dice si el perímetro urbano cabe"),
            ("T2.3r6: R deja de publicar si el perímetro cabe en el tercio norte", "como verdadero o falso"),
            ("T2.3r7: los tres valores más bajos, con los tres más altos", "los tres más bajos del mapa de R son"),
            ("T2.3r7: un valor de los tres más bajos, 0.01 más alto", "los tres más bajos del mapa de R son"),
            ("T2.3r7: los tres más bajos con un departamento cambiado", "los tres más bajos del mapa de R son"),
            ("T2.3r7: el cuarto valor más bajo del mapa empata con el tercero", "empata con el cuarto"),
            ("T2.3r7: el mapa de la deserción declara un departamento de más", "deserción: el mapa de R trae"),
            ("T2.3r8: un cuarto departamento metido en la lista de los tres más bajos", "no se lee entera"),
            ("T2.3: el mapa de Bogotá pierde un borde", "no trae los tres bordes"),
            ("T2.3: la lectura de Bogotá pone una sede urbana en el resto del Distrito", "no cuadra con las sedes de cada ventana"),
            ("T2.3: el Distrito sale más denso que el perímetro urbano", "ya no bajan del perímetro urbano"),
            ("T2.3: una intensidad de Bogotá no es sus sedes entre su área", "no es sus sedes entre su área"),
            ("T2.3: el rectángulo de las sedes cabe en el Distrito", "ya no se sale del Distrito"),
            ("T2.3: el rectángulo dibujado en Bogotá no ciñe a las sedes", "no es el que ciñe a las sedes"),
            ("T2.3: con el rectángulo de los pinos la intensidad baja", "la intensidad ya no sube"),
            ("T2.3: un mapa del módulo 2 pierde su mando de la pregunta", "sin el mando que la enseña"),
            ("T2.3: el capítulo vuelve a escribir en la paleta del motor", "vuelve a escribir en la paleta"),
            ("T2.2: el acento de la plantilla deja de ser el naranja", "el acento de la plantilla ya no es el naranja"),
            ("T2.2: la plantilla pierde el ámbar que se cambia por amarillo", "ya no trae el ámbar"),
            ("T2.2: las estaciones de San Andrés caen dentro del contorno", "se ven sobre el mar"),
            ("T2.2: un par sin estrato deja de acercarse al cero", "ya no «se acercan al cero»"),
            ('T2.2: la banda del marcador vuelve a medirse en píxeles', 'marcador:'),
            ('T2.2: una bomba de Snow se queda sin celda', 'no hay una celda por bomba'),
            ('T2.2: dos bombas de Snow se cambian la celda', 'fuera de la celda de la bomba'),
            ('T2.2: el mapa de Snow vuelve a llevar pie de leyenda', 'pie de leyenda'),
            ('T2.2: la paleta de la plantilla pierde el bermellón', 'ya no es la que el cambio de color'),
            ('T2.2: la paleta de la plantilla ya trae el naranja del acento', 'ya trae el naranja del acento'),
            ('T2.2: la rampa del zinc vuelve a ser lineal', 'ya no recorre el logaritmo'),
            ('T2.2: el Mosa pierde una orilla', 'las dos orillas'),
            ('T2.2: un punto del Mosa se corre diez metros', 'Mosa: la tabla de respaldo'),
            ('T2.2: un pino se corre una centésima', 'japanesepines: la tabla de respaldo'),
            ('T2.2: la rampa de la temperatura deja de ir de oscuro a claro', 'de oscuro a claro'),
            ('T2.2: la plantilla ya trae una paleta termica', 'ya trae una paleta «termica»'),
            ('T2.2: el mapa del IDEAM pierde el contorno', 'no trae el contorno'),
            ('T2.2: las franjas de altitud no suman las estaciones', 'franjas de altitud'),
            ('T2.2: un campo pierde el centro', 'simétrica y centrada en 0'),
            ('T2.2: una realización va con escala propia', 'ya no comparten escala'),
            ('T2.2: el recuento por clase de un campo no suma', '`tam` no reparte'),
            ('T2.2: el campo vuelve a la rejilla de 28', 'ya no va en la retícula de la simulación'),
            ('T2.2: el campo destacado no es la réplica 1', 'ya no es la réplica 1'),
            ('T2.2: el título del campo vuelve a decir «rango»', 'vuelve a llamar «rango»'),
            ('T2.2: la ventana del acercamiento se sale del mapa', 'se sale de la caja'),
            ('T2.2: el acercamiento declara celdas que no son columnas por filas', 'no son columnas por filas'),
            ('T2.2: una celda del caso queda fuera del acercamiento', 'queda fuera del acercamiento'),
            ('T2.2: el porcentaje de rechazos ya no cabe en un decimal', 'ya no cabe en un decimal'),
            ('T2.2: los pares que se alejan del 0 no son los que cuenta R', 'ya no cuentan lo que R publica'),
            ('T2.2: un pliegue se queda sin estaciones', 'no reparte las estaciones en los pliegues'),
            ('T2.2: los bloques del mapa no tienen los tamaños publicados', 'no tienen los tamaños publicados'),
            ('T2.2: la vecina más próxima ya no separa los dos repartos', '«casi nunca» y «casi siempre»'),
            ('T2.2: la barra de los bloques ya no supera la desviación típica', 'ya no supera la desviación típica'),
            ('T2.2: el deslizador de rho pierde el de Colombia', 'ya no salen de la rejilla de R'),
            ('T2.2: el rho de Colombia cae sobre otra posición del deslizador', 'coincide con otra posición'),
            ('T2.2: la cobertura vuelve al lienzo de los errores estándar', 'vuelven a compartir lienzo'),
            ("T3.2: la matriz de pesos vuelve a escribirse sin negrita", "una W sin negrita hace de matriz de pesos"),
            ("T3.2: la prosa deja de escribir la matriz de pesos en negrita", "ya no escribe la matriz de pesos"),
            ("T3.2: el eje del variograma vuelve a decir «rezago»", "«rezago» que no es «rezago espacial»"),
            ("T3.2: vuelve «el I de Moran»", "vuelve «el I» de Moran"),
            ("T3.2: el glosario pierde la fila de λ̂", "escribe λ̂ y el glosario no le da fila"),
            ("T3.2: el glosario pierde la sigla CSR", "la sigla CSR y el glosario no le da fila"),
            ("T3.2: la fila de ρ vuelve a ser solo el SAR", "la fila de ρ del glosario"),
            ("T3.2: la fila del rezago espacial vuelve a «Wy»", "una W sin negrita hace de matriz de pesos"),
            ("T3.2r2: la matriz de pesos W, justo después de «ventana»", "una W sin negrita hace de matriz de pesos"),
            ("T3.2r2: «este I de Moran»", "vuelve «el I» de Moran"),
            ("T3.2r2: «el I departamental»", "vuelve «el I» de Moran"),
            ("T3.2r2: la fila de ρ dice «correlación» para negarla", "la fila de ρ del glosario"),
            ("T3.3: el panel de la ergodicidad deja de arrancar oculto", "no está una sola vez, oculto"),
            ("T3.3: el botón del panel de E[s²] nombra otro id", "ningún botón de derivación nombra el panel"),
            ("T3.3: el panel de Clark-Evans acaba sin su valor p", "no lleva la cifra en que acaba"),
            ("T3.3: el módulo 6 deja de decir «ergodicidad»", "el módulo 6 no dice «ergodicidad»"),
            ("T3.3: las células pasan a rotularse «Agregado»", "la tabla de Clark-Evans rotula"),
            ("T3.3: con Donnelly el p de los pinos baja", "con Donnelly el p de los pinos ya no sube"),
            ("T3.3: la sd medida se aparta de la exacta más que el ruido", "el panel lo llama ruido"),
            ("T3.3: al rellenar, la sd de la media se aleja de su límite", "ya no está en su límite"),
            ("T3.3: la ergodicidad apunta a otra fila del techo", "no es la última de la tabla del techo"),
            ("T3.3r2 A: la z de las secuoyas en la tabla es la de Donnelly", "no da en la fila de"),
            ("T3.3r2 B: el límite del relleno y el valor con 4 096, intercambiados",
             "no dice el límite del relleno"),
            ("T3.3r2 E: el cierre de E[I] dice −1/(n′ − 1)", "el cierre de E[I] ya no dice"),
            ("T3.3r2 G: la nota del borde da el p sin corregir como el de Donnelly",
             "la nota del borde no da la z y el p de Donnelly"),
            ("T3.3r2 H: la definición cita la sd de la ampliación", "la definición de ergodicidad no cita"),
            ("T3.3r2 J: el pie de la tabla dice Donnelly", "el pie de la tabla de Clark-Evans no dice"),
            ("T3.3r2 K: el cierre de E[s²] da la esperada como media de las réplicas", "el cierre de E[s²] no da"),
    ):
        ESPERA[_nombre] = _mensaje

    # --- R5 · T5.2: los ejercicios, su código, su dato y sus lecturas --------
    # Una inyección por guarda de `guardas_de_t52()` y por cada paro nuevo,
    # con el mensaje que TIENE que salir.
    T52 = []

    def t52(nombre, mensaje, superficie, *accion):
        if superficie == "ensamblador":
            txt(nombre, superficie, *accion)
        else:
            obj(nombre, superficie, accion[0])
        T52.append((nombre, mensaje))

    def _sin_filas(clave, trozo):
        return lambda o: o[clave].__setitem__(
            "pasos", [q for q in o[clave]["pasos"] if trozo not in q["paso"]])

    def _lectura(clave, f):
        # Regla 3 del arnés, también aquí: si la función no cambia la lectura,
        # la inyección no prueba nada y se dice (R5 · T5.2r3: una sustitución
        # buscaba una cifra con cinco decimales que la lectura ya da con dos).
        def accion(o):
            nueva = f(o[clave]["lectura"], o[clave]["solucion"])
            if nueva == o[clave]["lectura"]:
                raise SystemExit(f"INERTE: la inyección sobre la lectura de {clave} no cambia nada")
            o[clave]["lectura"] = nueva
        return accion

    t52("T5.2: la solución del ejercicio 6 pierde su código", "no trae su código en R y en Python",
        "ensamblador", "{ejercicio(6, S['e6'], datos=E6_DATOS, codigo=E6_CODIGO)}",
        "{ejercicio(6, S['e6'], datos=E6_DATOS)}")
    t52("T5.2: el código de las soluciones deja de anunciar su salida", "no anuncia ninguna salida",
        "ensamblador", 'return html.escape(s.strip("\\n"), quote=False)',
        'return html.escape(s.strip("\\n").replace("#>", "# >"), quote=False)')
    t52("T5.2: la tabla del ejercicio 2 pierde los tramos de desacuerdo",
        "la tabla del ejercicio 2 no trae", "soluciones", _sin_filas("e2", "Tramo de desacuerdo"))
    t52("T5.2: el código de R del ejercicio 8 calla el RMSE sin el departamento",
        "el código de R del ejercicio 8 no da", "ensamblador",
        "#> sin la estacion = «r_una» | sin el departamento = «r_dep»\n# de donde salen",
        "#> sin la estacion = «r_una»\n# de donde salen")
    t52("T5.2: el ejercicio 6 pierde el enlace de descarga de su archivo",
        "el código del ejercicio 6 lee entrega/datos/taller1_estaciones.gpkg y el ejercicio no enlaza",
        "ensamblador",
        'E6_DATOS = datos_varios(["estaciones"], "el archivo de estaciones del Taller&nbsp;1, el mismo del '
        'ejercicio 3.")', 'E6_DATOS = ""')
    t52("T5.2: el código del ejercicio 7 lee un archivo que no es del extracto",
        "el código del ejercicio 7 lee entrega/datos/taller3.gpkg, que no es del extracto", "ensamblador",
        "mun = gpd.read_file(f_mun)\n\n# (a) lo que pesa",
        'mun = gpd.read_file(f_mun)\notra = gpd.read_file("entrega/datos/taller3.gpkg")\n\n# (a) lo que pesa')
    t52("T5.2: los ejercicios dejan de decir de qué módulo son", "no dice de qué módulo es",
        "ensamblador", '<span class="ejercicio-modulo text-sm">({de}.)</span>', "")
    t52("T5.2: el módulo 3 se queda sin ejercicio", "ningún ejercicio practica los módulos [3]",
        "soluciones", lambda o: o["e6"].__setitem__("modulos", [5]))
    t52("T5.2: la tabla del ejercicio 1 pierde su nulo", "no publica su referencia",
        "soluciones", _sin_filas("e1", "(c)"))
    t52("T5.2: el ejercicio 1 deja de declarar las unidades", "no declara en qué unidades",
        "ensamblador", "coordenadas del plano equivale a 100 metros, con un origen arbitrario</span>",
        "coordenadas del plano va en lo suyo, con un origen arbitrario</span>")
    # Ronda 2 de T5.2: lo que el verificador encontró.
    t52("T5.2r2 V-01: el módulo 1 vuelve a decir que el plano no tiene escala", "no tiene escala",
        "ensamblador", "en las unidades del plano. <span data-afirma",
        "en las unidades del plano, que no tiene escala publicada. <span data-afirma")
    t52("T5.2r2 V-10: la conclusión vieja del ejercicio 1 vuelve con otra forma",
        "vuelve a «geométrico, no epidemiológico»", "soluciones",
        _lectura("e1", lambda l, s: l + " El argumento es geométrico y no es epidemiológico."))
    t52("T5.2r2 V-03: sobre las calles la media del nulo es otra", "la media aguanta el marco",
        "soluciones", lambda o: o["e1"]["solucion"]["nulo_calles"].__setitem__("media_factor", 1.4))
    t52("T5.2r2 V-03: la lectura del ejercicio 1 calla el valor p sobre las calles",
        "no cita el valor p sobre las calles", "soluciones",
        _lectura("e1", lambda l, s: l.replace(f"{s['nulo_calles']['p']:.5f}", "un valor mayor")))
    t52("T5.2r2 V-03: la lectura del ejercicio 1 calla dónde vivía la gente", "mezcla la bomba con dónde vivía",
        "soluciones", _lectura("e1", lambda l, s: l.replace("dónde vivía la gente", "la geometría")))
    t52("T5.2r2 V-02: el RMSE de la red vuelve a darse como el error de Vaupés",
        "vuelve a dar el RMSE de la red como el error del ejemplo", "soluciones",
        _lectura("e8", lambda l, s: l + " Dar el primer RMSE en Vaupés sería anunciar de menos."))
    t52("T5.2r2 V-02: en Vaupés las vecinas fallan como en el promedio de la red",
        "el ejemplo ya no es el caso que la lectura cuenta", "soluciones",
        lambda o: o["e8"]["solucion"].__setitem__("ejemplo_error_vecinas", 5.4))
    t52("T5.2r2 V-02: la lectura del ejercicio 8 calla el error de la recta en Vaupés",
        "no cita el error de la recta en el ejemplo", "soluciones",
        _lectura("e8", lambda l, s: l.replace(f"equivoca ahí en {s['ejemplo_error_recta']:.2f}",
                                              "equivoca ahí en más")))
    t52("T5.2r2 V-04: la lectura del ejercicio 5 vuelve a «la tasa no depende del tamaño»",
        "vuelve a decir que la tasa no depende del tamaño", "soluciones",
        _lectura("e5", lambda l, s: l + " En suma, la tasa no depende del tamaño."))
    t52("T5.2r2 V-04: la tasa deja de variar más en los condados pequeños",
        "vuelve a decir que la tasa no depende del tamaño", "soluciones",
        lambda o: o["e5"]["solucion"]["nc"].__setitem__("sd_tasa_mitad_menor", 0.8))
    # Ronda 3 de T5.2: las variantes que la reverificación coló, una a una.
    t52("T5.2r3 R-03: «no tiene una escala publicada», con el artículo", "no tiene una escala",
        "ensamblador", "en las unidades del plano. <span data-afirma",
        "en las unidades del plano, que no tiene una escala publicada. <span data-afirma")
    t52("T5.2r3 R-03: «de escala desconocida»", "escala desconocida",
        "ensamblador", "en las unidades del plano. <span data-afirma",
        "en las unidades del plano, que son de escala desconocida. <span data-afirma")
    t52("T5.2r3 R-03: «unidades arbitrarias»", "unidades arbitrarias",
        "ensamblador", "en las unidades del plano. <span data-afirma",
        "en unidades arbitrarias. <span data-afirma")
    t52("T5.2r3 R-04: file.path con los dos trozos de la carpeta", "arma una ruta de `entrega/datos` a trozos",
        "ensamblador", "mun <- st_read(f_mun, quiet = TRUE)\n\n# (a) lo que pesa",
        'mun <- st_read(f_mun, quiet = TRUE)\notra <- read.csv(file.path("entrega", "datos", "cap1_meuse.csv"))'
        '\n\n# (a) lo que pesa')
    t52("T5.2r3 R-04: os.path.join con los dos trozos de la carpeta", "arma una ruta de `entrega/datos` a trozos",
        "ensamblador", "mun = gpd.read_file(f_mun)\n\n# (a) lo que pesa",
        'mun = gpd.read_file(f_mun)\notra = gpd.read_file(os.path.join("entrega", "datos", "cap1_meuse.csv"))'
        '\n\n# (a) lo que pesa')
    t52("T5.2r3 R-04: pathlib con los dos trozos de la carpeta", "arma una ruta de `entrega/datos` a trozos",
        "ensamblador", "mun = gpd.read_file(f_mun)\n\n# (a) lo que pesa",
        'mun = gpd.read_file(f_mun)\notra = gpd.read_file(Path("entrega") / "datos" / "cap1_meuse.csv")'
        '\n\n# (a) lo que pesa')
    t52("T5.2r3 R-01: la lectura del ejercicio 4 vuelve a «es de la escala y no de las fronteras»",
        "vuelve a decir que el salto es de la escala", "soluciones",
        _lectura("e4", lambda l, s: l + " En suma, el salto es de la escala y no de las fronteras."))
    t52("T5.2r3 R-01: con 33 conglomerados la correlación alcanza la departamental",
        "ya no queda entre la de 150 y la departamental", "soluciones",
        lambda o: o["e4"]["solucion"].__setitem__("r_max_dep", 0.83))
    t52("T5.2r3 R-01: la lectura del ejercicio 4 calla lo que ponen las fronteras",
        "no cita lo que ponen las fronteras", "soluciones",
        _lectura("e4", lambda l, s: l.replace(f"{s['salto_fronteras']:.5f}", "el resto")))
    t52("T5.2r3 R-02: la tasa más alta del ejercicio 5 pasa a ser de un condado pequeño",
        "la tasa más alta ya no es un exceso firme", "soluciones",
        lambda o: o["e5"]["solucion"]["nc"]["tasa_maxima"].__setitem__("en_cuarto_menor", True))
    t52("T5.2r3 R-02: el ejemplo de tasa frágil tiene muchas muertes",
        "la tasa más alta ya no es un exceso firme", "soluciones",
        lambda o: o["e5"]["solucion"]["nc"]["tasa_fragil"].__setitem__("muertes", 16))
    t52("T5.2r3 R-02: la lectura del ejercicio 5 vuelve a mandar desconfiar de todos",
        "vuelve a mandar desconfiar de todos", "soluciones",
        _lectura("e5", lambda l, s: l + " Son los condados de los que menos hay que fiarse."))
    t52("T5.2r3 R-06: en la mitad de la mediana las vecinas ganan a la recta",
        "el ejemplo ya no es el caso que la lectura cuenta", "soluciones",
        lambda o: o["e8"]["solucion"].__setitem__("rmse_recta_altitud_parecida", 2.5))
    t52("T5.2r2 V-11: el código del ejercicio 7 arma la ruta a trozos", "arma una ruta de `entrega/datos` a trozos",
        "ensamblador", "mun = gpd.read_file(f_mun)\n\n# (a) lo que pesa",
        'mun = gpd.read_file(f_mun)\notra = gpd.read_file(os.path.join("entrega/datos", "cap1_meuse.csv"))'
        '\n\n# (a) lo que pesa')
    t52("T5.2: el valor p del ejercicio 1 no es el de sus recolocaciones",
        "el valor p o el cociente sobre el nulo no salen", "soluciones",
        lambda o: o["e1"]["solucion"]["nulo"].__setitem__("n_mayor_o_igual", 400))
    t52("T5.2: la lectura del ejercicio 1 cita otra media del nulo", "no cita la media del nulo",
        "soluciones", _lectura("e1", lambda l, s: l.replace(f"{s['nulo']['media_factor']:.5f}", "1.70000")))
    t52("T5.2: otra celda alcanza el factor de Broad Street", "alguna otra celda alcanza",
        "soluciones", lambda o: o["e1"]["solucion"]["otras_celdas"].__setitem__("n_alcanzan_broad", 1))
    t52("T5.2: el nulo del ejercicio 1 deja casi todo el alejamiento al dato",
        "la geometría ya no pone la mayor parte", "soluciones",
        lambda o: o["e1"]["solucion"]["nulo"].__setitem__("media_factor", 1.2))
    t52("T5.2: el exceso del ejercicio 1 pasa a la distancia a la bomba siguiente",
        "el exceso ya no está en la distancia a la propia bomba", "soluciones",
        lambda o: o["e1"]["solucion"].__setitem__("d_sin_vs_nulo_pct", -30.0))
    t52("T5.2: la lectura del ejercicio 1 vuelve a «no epidemiológico»", "vuelve a «geométrico, no epidemiológico»",
        "soluciones", _lectura("e1", lambda l, s: l + " El argumento es geométrico, no epidemiológico."))
    t52("T5.2: el enunciado del ejercicio 4 calla que las medias son sin ponderar",
        "no da la semilla de k-medias o no dice", "soluciones",
        lambda o: o["e4"].__setitem__("enunciado", o["e4"]["enunciado"].replace("sin ponderar", "")))
    t52("T5.2: con otra semilla el r de los conglomerados pasa del departamental",
        "ese recorrido ya no queda entre la municipal y la departamental", "soluciones",
        lambda o: o["e4"]["solucion"]["otras_semillas"].__setitem__("r_max", 0.9))
    t52("T5.2: la media de las tasas del ejercicio 5 cae al otro lado", "no dice de qué lado queda",
        "soluciones", lambda o: o["e5"]["solucion"]["nc"].__setitem__("media_sobre_estado", False))
    t52("T5.2: el archivo de pinos del ejercicio 5 trae una columna de valor",
        "ya no son uno sin más columnas que la posición", "soluciones",
        lambda o: o["e5"]["solucion"]["tres"][0].__setitem__("columnas_valor", 1))
    t52("T5.2: la altitud del ejercicio 6 queda menos autocorrelacionada que la temperatura",
        "ya no se cumple altitud > temperatura", "soluciones",
        lambda o: o["e6"]["solucion"].__setitem__("I_altitud", 0.5))
    t52("T5.2: el ejercicio 7 manda los patrones puntuales a un paquete que necesita sf",
        "nombra un paquete que no está en la tabla del módulo 8, o", "soluciones",
        lambda o: o["e7"]["solucion"]["paquetes"].__setitem__("patron", "spdep"))
    t52("T5.2: los bytes por vértice del ejercicio 7 dejan de ser dos coordenadas",
        "los bytes por vértice ya no son poco más", "soluciones",
        lambda o: o["e7"]["solucion"]["departamentos"].__setitem__("bytes_por_vertice", 40.0))
    t52("T5.2: las vecinas del ejercicio 8 mejoran de verdad a la media",
        "el orden recta < sin la estación", "soluciones",
        lambda o: o["e8"]["solucion"].__setitem__("rmse_media", 9.0))
    t52("T5.2: el ejemplo del ejercicio 8 ya no es el del enunciado",
        "el departamento del ejemplo no está", "soluciones",
        lambda o: o["e8"]["solucion"].__setitem__("ejemplo", "Guainía"))
    t52("T5.2: un campo del código de una solución se queda sin rellenar",
        "queda un campo sin rellenar", "ensamblador",
        's_fro=n(e4s["salto_fronteras"]), bajo_dep=e4s["queda_bajo_departamental"])',
        's_fro=n(e4s["salto_fronteras"]))')
    t52("T5.2: el precálculo trae un ejercicio menos que pistas hay", "pistas para",
        "soluciones", lambda o: o["meta"].__setitem__("n_ejercicios", 7))
    t52("T5.2: el número de ejercicios no se puede escribir en letra", "no hay cómo escribirlo en letra",
        "ensamblador", '_EN_LETRA_EJ = {4: "cuatro", 5: "cinco", 6: "seis", 7: "siete", 8: "ocho"}',
        '_EN_LETRA_EJ = {4: "cuatro", 5: "cinco", 6: "seis", 7: "siete"}')
    for _nombre, _mensaje in T52:
        ESPERA[_nombre] = _mensaje

    return D


# =====================================================================
# Qué guarda ha disparado: MEDIDO, no deducido del mensaje
#
# La primera versión emparejaba el texto del `MAL` con el trozo literal más
# largo de cada `problemas.append`. Funcionaba hasta que una inyección tocó el
# mensaje de la propia guarda —la de las líneas `#>` reescribe el marcador que
# la guarda nombra— y el informe dijo «sin ver disparar» de una guarda que
# acababa de dispararse. Un arnés cuya cobertura se equivoca es peor que uno
# sin cobertura, porque invita a añadir inyecciones que ya sobran.
#
# Ahora se traza la EJECUCIÓN: `sys.settrace` anota qué líneas del ensamblador
# se pisan, y de ellas las que son un `problemas.append`. Se identifica cada
# guarda por su ORDINAL —la enésima del archivo— y no por su número de línea,
# porque una inyección de texto puede desplazar las líneas de la copia.
DRIVER = '''
import json, pathlib, runpy, sys
OBJETIVO, LINEAS, DESTINO = sys.argv[1], set(json.loads(sys.argv[2])), sys.argv[3]
vistas = set()
def traza(marco, evento, arg):
    if marco.f_code.co_filename != OBJETIVO:
        return None
    if evento == "line" and marco.f_lineno in LINEAS:
        vistas.add(marco.f_lineno)
    return traza
sys.argv = [OBJETIVO]
codigo = 0
sys.settrace(traza)
try:
    runpy.run_path(OBJETIVO, run_name="__main__")
except SystemExit as e:
    # `sys.exit("mensaje")` sale con codigo 1 y escribe el mensaje por
    # stderr — asi paran las guardas de ancla del ensamblador. Con un
    # `isinstance(e.code, int)` a secas se leian como 0 y el arnes cantaba
    # SE COLO de un defecto que el ensamblador habia parado en seco.
    # Encontrado en T2.2, con la primera inyeccion que llego a una de ellas.
    if e.code is None:
        codigo = 0
    elif isinstance(e.code, int):
        codigo = e.code
    else:
        print(e.code, file=sys.stderr)
        codigo = 1
finally:
    sys.settrace(None)
    pathlib.Path(DESTINO).write_text(json.dumps(sorted(vistas)))
sys.exit(codigo)
'''


def corre(tmp: pathlib.Path, guion: pathlib.Path,
          rutas: dict[str, pathlib.Path]) -> tuple[int, str, set[int]]:
    entorno = dict(os.environ)
    for superficie, ruta in rutas.items():
        var = SUPERFICIES[superficie][0]
        if var:
            entorno[var] = str(ruta)
    entorno["CAP1_DESTINO"] = str(tmp / "salida.html")
    entorno["ESPACIAL_RAIZ"] = str(RAIZ)   # la bibliografía real, no la de la copia
    # Los ordinales de la COPIA, que es la que se ejecuta: una sustitución de
    # texto puede haberle movido las líneas respecto del original.
    orden = {ln: i for i, (ln, _) in enumerate(inventario(guion))}
    driver = tmp / "_driver.py"
    driver.write_text(DRIVER, encoding="utf-8")
    marcas = tmp / "_marcas.json"
    marcas.unlink(missing_ok=True)
    res = subprocess.run(
        [sys.executable, str(driver), str(guion),
         json.dumps(sorted(orden)), str(marcas)],
        capture_output=True, text=True, cwd=str(RAIZ), env=entorno)
    pisadas = set()
    if marcas.exists():
        pisadas = {orden[ln] for ln in json.loads(marcas.read_text()) if ln in orden}
    return res.returncode, res.stdout + res.stderr, pisadas


def males(salida: str) -> list[str]:
    """Las líneas de diagnóstico, de las dos formas que tiene el ensamblador.

    `MAL ` es la guarda que acumula y sigue; `PARADO:` es la que no puede
    seguir y para en seco. Las dos DICEN qué pasa, que es lo que separa
    cazar de reventar (T1.3.i). Hasta T2.2 solo se reconocía la primera, y
    un paro duro se contaba como defecto colado.
    """
    return [l.strip()[5:].strip() if l.strip().startswith("MAL ") else l.strip()
            for l in salida.splitlines()
            if l.strip().startswith("MAL ") or l.strip().startswith("PARADO:")]


# =====================================================================
def main() -> int:
    for _, origen in SUPERFICIES.values():
        if not origen.exists():
            print(f"PARADO: falta {origen}")
            return 1

    guardas = inventario()
    originales = {n: o.read_bytes() for n, (_, o) in SUPERFICIES.items()}
    publicado_antes = PUBLICADO.read_bytes() if PUBLICADO.exists() else None

    tmp = pathlib.Path(tempfile.mkdtemp(prefix="prueba_ensambla_cap1_"))
    limpias = {}
    for nombre, (_, origen) in SUPERFICIES.items():
        limpias[nombre] = tmp / origen.name
        shutil.copy(origen, limpias[nombre])

    # Los módulos que el ensamblador importa viajan con él, y NO son
    # superficies: no se envenenan, porque no son entrada del capítulo sino
    # parte de la herramienta. Sin esta copia el arnés muere en el control de
    # entrada con un ModuleNotFoundError, que es un rojo que no dice nada del
    # ensamblador. Lo estrenó `baraja_opciones.py` el 2026-09-02; el 2026-11-02 se
    # sumó `describe_mapa.py`, las guardas de «Describir el mapa», y el 2026-11-12 los
    # de la capa de fuentes: el ensamblador escribe las citas con `genera_referencias.genera()`.
    # R3 · T3.4: `mide_duraciones_cap1.py`, que la guarda de las duraciones importa.
    for auxiliar in ("baraja_opciones.py", "pon_boton_indice.py", "describe_mapa.py",
                     "genera_referencias.py", "fuentes_config.py", "mide_duraciones_cap1.py"):
        origen = ENSAMBLADOR.parent / auxiliar
        if not origen.exists():
            print(f"PARADO: falta {origen}")
            return 1
        shutil.copy(origen, tmp / auxiliar)

    print("=" * 70)
    print("  prueba_ensambla_cap1.py — el arnés de las guardas de compilación")
    print("=" * 70)
    print(f"  {len(guardas)} guardas inventariadas en {ENSAMBLADOR.name} "
          f"(leídas del código, no de una lista)")

    # --- CONTROL DE ENTRADA -------------------------------------------
    cod, sal, _ = corre(tmp, limpias["ensamblador"], dict(limpias))
    if cod != 0:
        print("\n  PARADO: el ensamblador no sale limpio sobre el original.")
        print("  Cualquier acierto posterior sería falso.\n")
        for m in males(sal):
            print(f"    {m}")
        if not males(sal):
            print(sal[-2000:])
        return 1
    print("  OK   control de entrada · el ensamblador sale limpio sin inyectar nada\n")

    vistas: set[int] = set()   # ordinales de guarda que se han visto disparar
    cazados = inertes = colados = 0

    for nombre, superficie, tipo, accion in defectos():
        rutas = dict(limpias)
        roto = tmp / ("roto_" + SUPERFICIES[superficie][1].name)
        if tipo == "falta":
            # La inyección es la AUSENCIA: no se escribe nada, solo se
            # redirige la superficie a un temporal que no se crea.
            roto = tmp / "no_existe.json"
            # Y la comprobación de inercia, AL REVÉS que en las otras dos.
            # Allí la pregunta es «¿de verdad cambió el archivo?»; aquí es
            # «¿de verdad no está?». Un temporal que sobreviviera a otra
            # inyección dejaría esta prueba sin sujeto: el ensamblador
            # saldría limpio y el arnés lo cantaría como «SE COLÓ» de una
            # guarda que nunca tuvo nada que cazar. Es la regla 3, leída de
            # derecha a izquierda.
            if roto.exists():
                print(f"[ INERTE ] {nombre}")
                print(f"      {roto.name} SÍ existe en el temporal — la "
                      f"inyección se queda sin ausencia que probar")
                inertes += 1
                continue
        elif tipo == "obj":
            o = json.loads(limpias[superficie].read_text(encoding="utf-8"))
            accion(o)
            roto.write_text(json.dumps(o, ensure_ascii=False), encoding="utf-8")
        else:
            texto = limpias[superficie].read_text(encoding="utf-8")
            # Una sustitución que no sustituye nada dejaría el archivo intacto
            # y el ensamblador saldría limpio: el arnés informaría «SE COLÓ»
            # de una guarda que nunca llegó a tener nada que cazar. Eso es una
            # avería del arnés, y se dice como tal.
            # La comprobación va PASO A PASO y no toda de golpe contra el
            # texto original: en las inyecciones de varios pares, los pares
            # intermedios trabajan sobre marcadores que el paso anterior acaba
            # de poner y que en el original no existen.
            ausente = None
            for viejo, nvo, veces in accion:
                if viejo not in texto:
                    ausente = viejo
                    break
                texto = (texto.replace(viejo, nvo) if veces == 0
                         else texto.replace(viejo, nvo, veces))
            if ausente is not None:
                print(f"[ INERTE ] {nombre}")
                print(f"      no está en {SUPERFICIES[superficie][1].name}: "
                      f"{ausente[:60]!r} — la inyección no prueba nada")
                inertes += 1
                continue
            roto.write_text(texto, encoding="utf-8")
        rutas[superficie] = roto

        cod, sal, pisadas = corre(tmp, rutas["ensamblador"], rutas)
        vistas |= pisadas
        ms = males(sal)
        if cod != 0 and ms and nombre in ESPERA and not any(ESPERA[nombre] in m for m in ms):
            # Paró, pero no la guarda que esta inyección existe para probar.
            colados += 1
            etiqueta = "OTRA"
            print(f"      se esperaba un MAL con «{ESPERA[nombre]}»")
        elif cod != 0 and ms:
            cazados += 1
            etiqueta = "CAZADO"
        elif cod != 0:
            # Salió mal sin decir por qué: excepción, no diagnóstico. Cuenta
            # como colado, porque una guarda que revienta deja de informar del
            # resto — la lección de T1.3.i.
            colados += 1
            etiqueta = "REVIENTA"
        else:
            colados += 1
            etiqueta = "SE COLÓ"
        print(f"[{etiqueta:^9}] {nombre}   ({superficie})")
        for m in ms[:2]:
            print(f"      {m[:120]}")
        if etiqueta == "REVIENTA":
            ultima = [l for l in sal.splitlines() if l.strip()][-1]
            print(f"      sin línea MAL · {ultima.strip()[:120]}")


    # --- CONTROL DE SALIDA --------------------------------------------
    print()
    cod, sal, _ = corre(tmp, limpias["ensamblador"], dict(limpias))
    print(f"  {'OK  ' if cod == 0 else 'MAL '} control de salida · el arnés no dejó "
          f"nada tocado")
    intactos = all(origen.read_bytes() == originales[n]
                   for n, (_, origen) in SUPERFICIES.items())
    print(f"  {'OK  ' if intactos else 'MAL '} los archivos fuente siguen byte a byte igual")
    igual_html = (publicado_antes is None
                  or PUBLICADO.read_bytes() == publicado_antes)
    print(f"  {'OK  ' if igual_html else 'MAL '} el capítulo publicado no se ha tocado")

    # --- LAS GUARDAS DE «DESCRIBIR EL MAPA» (2026-11-02) --------------
    # No son `problemas.append` del inventario —viven en
    # `guardas_de_las_descripciones()` y en `revisa_textos`—, así que el
    # recuento de arriba no las ve. Se rompen aquí una a una, en una copia
    # del ensamblador, y cada copia tiene que parar nombrando el defecto.
    print("\n  «Describir el mapa»: las guardas de las descripciones, rotas de una en una")
    fuente = ENSAMBLADOR.read_text(encoding="utf-8")
    ANTES = "DESCRIPCIONES = {\n"
    MUT_DESC = [
        ("los pinos sin `descripcion` en el registro",
         '''geomapa("cap1-pinos", "japanesepines", tabla=TABLA_PUNTOS,
              extra="      descripcion: " + json.dumps(DESC_PINOS, ensure_ascii=False))''',
         '''geomapa("cap1-pinos", "japanesepines", tabla=TABLA_PUNTOS)''', "no trae `descripcion`"),
        ("la descripción de Bogotá, corta", ANTES, 'DESC_BOGOTA_V["urbano"] = "Corto."\n' + ANTES, "caracteres"),
        ("Snow deja de apiñarse en Broad Street", ANTES, '_SN["pct_mas_cerca_broad"] = 30\n' + ANTES, "Snow:"),
        ("la deserción más alta, en el norte", ANTES, '_DS["mayores"][0]["zona"] = "norte"\n' + ANTES, "deserción:"),
        ("el campo deja de crecer con el alcance", ANTES, 'M["campos"][3]["rho_vecino"] = 0.99\n' + ANTES, "campo:"),
        ("la agregación con dos celdas iguales", ANTES, "_apor[0] = _apor[1]\n" + ANTES, "agregación:"),
        ("las estaciones frías, repartidas", ANTES, '_FR["n"][0] = 10\n' + ANTES, "IDEAM:"),
        ("el zinc alto, del otro lado de la nube", ANTES,
         'M["meuse"]["marcas"] = [-z for z in M["meuse"]["marcas"]]\n' + ANTES, "borde noroeste"),
    ]
    d_colados = 0
    for nombre_m, viejo, nuevo, espera in MUT_DESC:
        if fuente.count(viejo) != 1:
            d_colados += 1
            print(f"  INERTE  «{nombre_m}»: la cadena aparece {fuente.count(viejo)} veces y debía ser 1")
            continue
        copia = tmp / "ensambla_cap1_desc.py"
        copia.write_text(fuente.replace(viejo, nuevo), encoding="utf-8")
        cod_m, sal_m, _ = corre(tmp, copia, dict(limpias))
        linea = next((l.strip() for l in sal_m.splitlines() if espera in l), None)
        if cod_m != 0 and linea:
            print(f"  OK   «{nombre_m}» para el ensamblado: {linea[:84]}")
        else:
            d_colados += 1
            print(f"  MAL  «{nombre_m}» NO para el ensamblado (código {cod_m})")
    igual_html = igual_html and (publicado_antes is None or PUBLICADO.read_bytes() == publicado_antes)

    # --- R3 · T3.4: LOS USOS LEGÍTIMOS NO SALTAN -----------------------
    # La guarda de la crónica es de palabras, y una guarda de palabras que
    # salta sobre lo legítimo se acaba desactivando. Se le ponen delante, en
    # una copia, todos los usos que tiene que dejar pasar a la vez, y el
    # ensamblado tiene que salir limpio: el generador de números aleatorios en
    # la prosa, un formato (GeoJSON) y un archivo (versiones.json); «auditor» y
    # «JSON» en un comentario HTML, en un comentario de JavaScript, dentro de un
    # bloque de código y en un aviso de consola, que el estudiante no lee.
    print("\n  T3.4: los usos legítimos de esas palabras no paran el ensamblado")
    LEGITIMOS = [
        # R5 · T5.1r2 (V-14, V-15): la cuenta en cifra, y más abajo la entradilla
        # con otra frase y un «dos preguntas» que no habla del cuestionario.
        ("Diez preguntas de los cuatro tipos.",
         "10 preguntas de los 4 tipos. <!-- el auditor y el JSON, en un comentario --> Ninguna depende "
         "del generador de números aleatorios, ni del Generador de números pseudoaleatorios de R, ni de un "
         "GeoJSON, ni de <code>precalculo/versiones.json</code>."),
        ("    AUTOEVALUACIONES['cap1-diagnostica'] = [",
         "    // El auditor lee este JSON; el generador también.\n"
         "    const _avisoLegitimo = () => console.error('para quien depura: el JSON y el auditor');\n"
         "    AUTOEVALUACIONES['cap1-diagnostica'] = ["),
        ('cat(sprintf("%d de %d = %.5f %%\\\\n",',
         '# el JSON del auditor y su generador, en un comentario de R\ncat(sprintf("%d de %d = %.5f %%\\\\n",'),
        ("Diez preguntas, una por cada uno de los diez primeros módulos.",
         "Diez preguntas: una por módulo, del 1 al 10."),
        ("Intenta cada uno <strong>antes</strong> de abrir nada.",
         "Son cuatro problemas, con dos preguntas abiertas por problema. Intenta cada uno <strong>antes</strong> "
         "de abrir nada."),
        # R5 · T5.2r3 (R-03, R-04): «sin escalar» no es «sin escala», y un comentario
        # que nombra la carpeta no arma ninguna ruta.
        ("Aquí no se convierten: todo lo que el módulo",
         "Aquí no se convierten, y se comparan sin escalar las coordenadas: todo lo que el módulo"),
        ('f_dep <- "«f_dep»"',
         '# si guardaste los archivos en otro sitio, cambia entrega/datos por esa carpeta\nf_dep <- "«f_dep»"'),
        # V-13: una retroalimentación puede dejar de nombrar el tema; lo que cuenta es la pregunta.
        ("es un convenio distinto sobre las unidades sin vecinos. '",
         "es un convenio distinto sobre las unidades aisladas. '"),
        # R3 · T3.5r2 (V-F): un comentario que NOMBRA lo que no viaja no es leerlo.
        ("banda &lt;- function(lo, hi) {",
         "# Sin source() ni datos/procesado: todo sale de entrega/datos.\nbanda &lt;- function(lo, hi) {"),
    ]
    legit = fuente
    l_inertes = [v for v, _ in LEGITIMOS if legit.count(v) != 1]
    for viejo, nuevo in LEGITIMOS:
        legit = legit.replace(viejo, nuevo, 1)
    copia = tmp / "ensambla_cap1_legitimos.py"
    copia.write_text(legit, encoding="utf-8")
    cod_l, sal_l, _ = corre(tmp, copia, dict(limpias))
    l_ok = cod_l == 0 and not l_inertes and "Ensamblado limpio" in sal_l
    if l_inertes:
        print(f"  INERTE  {len(l_inertes)} ancla(s) de los usos legítimos no aparecen una sola vez: "
              f"{[v[:40] for v in l_inertes]}")
    elif l_ok:
        print(f"  OK   {len(LEGITIMOS)} inserciones legítimas a la vez · el ensamblado sale limpio")
    else:
        print(f"  MAL  los usos legítimos paran el ensamblado (código {cod_l}):")
        for m in males(sal_l)[:4]:
            print(f"      {m[:120]}")
    igual_html = igual_html and (publicado_antes is None or PUBLICADO.read_bytes() == publicado_antes)

    print("\n" + "=" * 70)
    print(f"  {len(MUT_DESC) - d_colados} de {len(MUT_DESC)} mutantes de las descripciones paran el ensamblado")
    print(f"  {cazados} de {cazados + colados} defectos cazados"
          + (f" · {inertes} inyección(es) INERTE(s)" if inertes else ""))
    sin_ver = [(l, f) for i, (l, f) in enumerate(guardas) if i not in vistas]
    print(f"  {len(vistas)} de {len(guardas)} guardas se han visto disparar")
    if sin_ver:
        print(f"\n  Sin ver disparar ({len(sin_ver)}). Se imprimen para que nadie tenga")
        print("  que fiarse de que están bien escritas:")
        for l, f in sin_ver:
            print(f"    · {ENSAMBLADOR.name}:{l}  {f[:78]}")
    print("=" * 70)

    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  usos legítimos de «auditor», «generador» y «JSON»: {'no saltan' if l_ok else 'SALTAN o inertes'}")
    ok = (colados == 0 and inertes == 0 and cod == 0 and intactos and igual_html and d_colados == 0
          and l_ok)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
