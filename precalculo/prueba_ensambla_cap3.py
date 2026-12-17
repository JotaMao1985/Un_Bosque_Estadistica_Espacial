#!/usr/bin/env python3
"""
prueba_ensambla_cap3.py — las guardas de «Describir el mapa» saben parar el
ensamblado

Material de Estadística Espacial 2026-II (20929). 2026-11-02.

POR QUÉ EXISTE. Desde esa fecha cada mapa del capítulo 3 lleva una
descripción larga —lo que se VE en él, para quien no lo ve—, y los
conmutables una por estado: cinco esquemas en Carolina del Norte y cinco en
la deserción, dos capas en el conteo y tres superposiciones en el coropleto
departamental. `ensambla_cap3.py` comprueba contra el dato lo que esas frases
afirman de la forma: que con intervalos iguales casi todo Carolina del Norte
cae en la primera clase, que la clase más oscura de la deserción no tiene
ningún municipio en el norte con intervalos iguales, que Bogotá apenas se ve
en el coropleto, que el contiguo encoge la Amazonía… Un `MAL` que nadie ha
visto salir puede estar bien escrito o puede ser incapaz de dispararse, y
desde fuera se ven igual: es la lección de T0.5. Aquí cada guarda se rompe a
propósito y tiene que parar.

CÓMO. El ensamblador se ejecuta en COPIA, en un directorio temporal, con
`CAP3_DESTINO` fuera de lo publicado (escribe el HTML antes de correr sus
guardas) y con UNA sustitución cada vez. Unos mutantes rompen el texto o el
cableado; otros, el dato que una frase afirma, inyectado justo después de que
el ensamblador lo lea: las dos cosas son lo que la guarda vigila. Cada copia
tiene que salir con error y nombrar el defecto. Un mutante cuya cadena no
aparece exactamente una vez es INERTE y también falla: no estaría probando
nada. Y antes de los mutantes, una copia SIN mutar tiene que salir limpia;
si no, un «cazado» no diría nada.

Uso:  python3 precalculo/prueba_ensambla_cap3.py
      (sale con 0 solo si todo está en verde; no toca lo publicado)
`audita_todo.sh` la recoge sola: busca `prueba_ensambla_cap${N}.py`.
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ENSAMBLADOR = RAIZ / "precalculo" / "ensambla_cap3.py"
CAPITULO = RAIZ / "Htmls_Espacial" / "capitulo-3-cartografia-maup.html"

# Donde se inyecta un dato: con todas las descripciones ya escritas y antes de
# las guardas, que corren en `main()`. La guarda ve el dato roto; el texto se
# escribió con el bueno, que es justo el desajuste que tiene que cazar.
ANTES_DE_LA_TABLA = "DESCRIPCIONES = {\n"

# (nombre, texto que aparece UNA vez en `ensambla_cap3.py`, su sustituto, lo
# que la salida tiene que decir).
MUTANTES = [
    ("Carolina del Norte sin `descripcion` en el registro",
     '''              ", descripcion: () => ncCapa === 'cambian' ? DESC3_NX : (ncCapa === 'conteo' ? DESC3_NC : DESC3_NT)[ncVista]"''',
     '''              ""''',
     "no trae `descripcion`"),
    ("la descripción de la presencia, corta",
     ANTES_DE_LA_TABLA, 'DESC_PRESENCIA = "Corto."\n' + ANTES_DE_LA_TABLA, "caracteres"),
    ("un esquema de Carolina del Norte, igual a la etiqueta",
     ANTES_DE_LA_TABLA,
     'DESC_NC[0] = "Los 100 condados de Carolina del Norte coloreados por SID74, por su tasa por 1 000 '
     'nacimientos o por si cambian de clase entre R y Python, con el esquema de clasificación que se elija."\n'
     + ANTES_DE_LA_TABLA, "repite la etiqueta"),
    ("intervalos iguales deja de llenar la primera clase",
     ANTES_DE_LA_TABLA, '_VNC["equal"]["tam"][0] = 40\n' + ANTES_DE_LA_TABLA, "intervalos iguales:"),
    ("los tres puntajes más bajos, de dos departamentos",
     ANTES_DE_LA_TABLA, '_baj[1]["depto"] = "Nariño"\n' + ANTES_DE_LA_TABLA, "puntaje medio:"),
    ("la deserción por intervalos iguales gana un municipio en el norte",
     ANTES_DE_LA_TABLA, '_OSC["equal"]["zonas"] = ["norte", "sur"]\n' + ANTES_DE_LA_TABLA,
     "dos municipios y ninguno en el norte"),
    ("la deserción por Fisher-Jenks se llena de norte",
     ANTES_DE_LA_TABLA, '_OSC["fisher"]["zonas_n"][_OSC["fisher"]["zonas"].index("norte")] = 20\n'
     + ANTES_DE_LA_TABLA, "Fisher-Jenks:"),
    ("head/tails pasa a tres clases",
     ANTES_DE_LA_TABLA, '_VDES["headtails"]["tam"].append(5)\n' + ANTES_DE_LA_TABLA, "head/tails:"),
    ("Bogotá deja de ser casi invisible en el coropleto",
     ANTES_DE_LA_TABLA, '_m7["area_pct_mapa"][_ix[_B]] = 2.0\n' + ANTES_DE_LA_TABLA, "coropleto:"),
    ("el dot density llena el oriente",
     ANTES_DE_LA_TABLA, '_dd["oriente"] = 100\n' + ANTES_DE_LA_TABLA, "dot density:"),
    ("el contiguo hace crecer la Amazonía",
     ANTES_DE_LA_TABLA, '_m7["area_pct_cont"][_ix[_AMZ]] = 12.0\n' + ANTES_DE_LA_TABLA, "contiguo:"),
    ("el hexágono más oscuro deja de ser casi todo de Bogotá",
     ANTES_DE_LA_TABLA, '_m7["hex_max_aporta_pct"] = 40.0\n' + ANTES_DE_LA_TABLA, "hexbin:"),
    # Del 2026-11-17: en un cartograma el área es el dato, y la silueta del motor
    # la falsea. La guarda mira el registro publicado de los cuatro mapas.
    ("el cartograma no contiguo vuelve a llevar silueta",
     '''    + geomapa('cap3-carto-ncont', 'dep_ncont', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"''', '''    + geomapa('cap3-carto-ncont', 'dep_ncont', 'verde',
              ", altoMax: 560, superpuestas: ['nombres']"''', "no apaga la silueta"),
    ("el cartograma contiguo vuelve a llevar silueta",
     '''    + geomapa('cap3-carto-cont', 'dep_cont', 'verde',
              ", silueta: false, altoMax: 560, superpuestas: ['nombres']"''', '''    + geomapa('cap3-carto-cont', 'dep_cont', 'verde',
              ", altoMax: 560, superpuestas: ['nombres']"''', "no apaga la silueta"),
    ("un municipio sin estudiantes aparece en el norte",
     ANTES_DE_LA_TABLA, '_SIN[0]["zona"] = "norte"\n' + ANTES_DE_LA_TABLA, "presencia:"),
    # Las guardas de la ronda 2 (2026-12-17): las figuras nuevas atan su prosa a un dato, y el dato se rompe justo
    # donde la guarda lo lee.
    ("el embudo deja de tener más de la mitad de los municipios fuera de la banda",
     '_EM = m2["embudo"]\n', '_EM = m2["embudo"]\n_EM["fuera_pct"] = 40.0\n', "la prosa del embudo"),
    ("la tasa vuelve a tener empates en los cortes",
     '_NCM, _NT, _PYM = m3["condado_mayor"], m3["tasa"], m3["python"]\n',
     '_NCM, _NT, _PYM = m3["condado_mayor"], m3["tasa"], m3["python"]\n_NT["n_empatados"] = 3\n',
     "la tasa no tiene empates"),
    ("la matriz del módulo 4 abrevia un esquema que ya no existe",
     '_ESQ_CORTO_M4 = {"Intervalos iguales"', '_ESQ_CORTO_M4 = {"Intervalos desiguales"', "abrevia los nombres"),
    ("tmap y GeoPandas dejan de discrepar en algún municipio",
     '_DPY = m6["desercion_py"]\n', '_DPY = m6["desercion_py"]\n_DPY["n_cambian"] = 0\n', "casi el mismo coropleto"),
    ("el Olson con factor común deja de ocupar más área que con Bogotá",
     '_OL = m7["olson"]\n', '_OL = m7["olson"]\n_OL["factor"] = 0.9\n', "el Olson, con un factor común"),
    ("la identidad del módulo 8 deja de cumplirse",
     '_ARIA_DESCOMP = (\n', '_mm["factor"] = 5.0\n_ARIA_DESCOMP = (\n', "descomposición del módulo 8"),
    ("la identidad del módulo 9 deja de cumplirse",
     '_base9 = {', '_pz["real"]["por_estudiantes"]["factor"] = 3.0\n_base9 = {', "descomposición del módulo 9"),
    ("el mapa de presencia cuenta otras unidades que las del módulo 11",
     'if _PRES["tam"][0] != len(_SIN):', '_PRES["tam"][0] = 3\nif _PRES["tam"][0] != len(_SIN):', "el mapa de presencia"),
    # Las guardas de la ronda 1 (2026-12-14): la prosa explica un mecanismo o nombra un orden, y el dato
    # que los sostiene se rompe justo después de leerlo.
    ("los puntajes más altos pasan a ser de municipios pequeños",
     '_tm = m2["tamano"]\n', '_tm = m2["tamano"]\n_tm["altos"]["n_mediana"] = 40\n', "módulo 2"),
    ("las repeticiones del módulo 1 pasan a ser de los que respetan k",
     "_NO_K = [e[\"esquema\"] for e in _kno]\n", "_NO_K = [e[\"esquema\"] for e in _kno]\nm1[\"n_distintos_respetan_k\"] = 20\n",
     "particiones repetidas"),
    ("head/tails de classInt deja de pararse en la deserción",
     "_HTP, _SDP = _PR[\"headtails\"], _PR[\"desv\"]\n",
     "_HTP, _SDP = _PR[\"headtails\"], _PR[\"desv\"]\n_HTP[\"cabeza_pct_desercion\"] = 31.0\n", "módulo 3"),
    ("los estables del módulo 4 dejan de ser de la clase 1",
     '_ht4 = m4["headtails"]\n', '_ht4 = m4["headtails"]\nm4["estables_por_clase"] = [200, 0, 0, 0, 25]\n', "módulo 4"),
    ("una cualitativa aguanta en gris",
     '_prot = _V5["protanopia"]\n', '_prot = _V5["protanopia"]\n_V5["gris"]["otras_por_encima"] = [{"id": "Set2"}]\n',
     "módulo 5"),
    ("tmap entrega las clases que pide",
     '_ggq = m6["ggplot2_cuantiles"]\n', '_ggq = m6["ggplot2_cuantiles"]\n_dfT["n_clases_desercion"] = _dfT["n"]\n',
     "módulo 6"),
    ("el contiguo sin `prepare` también se estanca",
     '_pp = m7["prepare_contiguo"]\n', '_pp = m7["prepare_contiguo"]\n[b.__setitem__("corr", 0.84) for b in _pp["none"]]\n',
     "módulo 7"),
    ("la covarianza entre municipios deja de estar más concentrada",
     '_me, _po = m8["mecanismo"], m8["ponderada"]\n',
     '_me, _po = m8["mecanismo"], m8["ponderada"]\n_me["municipios"]["cov"] = 9.0\n', "módulo 8"),
    ("sin ponderador la brecha se cierra",
     '_pz, _pie9 = m9["partes_entre_zonas"], m9["piezas"]\n',
     '_pz, _pie9 = m9["partes_entre_zonas"], m9["piezas"]\n_sp["brecha_sin_ponderar"] = 0.01\n', "módulo 9"),
    ("por estudiantes las contiguas dejan tanta covarianza como las arbitrarias",
     '_apz = m9["arbitrarias_por_zonas"]\n', '_apz = m9["arbitrarias_por_zonas"]\n_ce["factor"] = 0.99 * _ae["factor"]\n', "módulo 9"),
    ("c/√(ab) pasa a ser menor que 1 en todas las contiguas",
     '_apz = m9["arbitrarias_por_zonas"]\n', '_apz = m9["arbitrarias_por_zonas"]\n_ce["pct_factor_menor_1"] = 100.0\n', "módulo 9"),
    ("la media al azar deja de depender del número de zonas",
     '_apz = m9["arbitrarias_por_zonas"]\n', '_apz = m9["arbitrarias_por_zonas"]\n_apz[-1]["media"] = _apz[0]["media"]\n', "módulo 9"),
    ("a los veinte más bajos los explica el ruido",
     '_br = _tm["bajos_ruido"]\n', '_br = _tm["bajos_ruido"]\n_br["ee_max"] = 30.0\n', "módulo 2"),
    ("entre departamentos la covarianza deja de ir con el puntaje",
     '_mm, _md, _mz = _me["municipios"], _me["departamentos"], _me["azar"]\n',
     '_mm, _md, _mz = _me["municipios"], _me["departamentos"], _me["azar"]\n_md["cov"] = 9.5\n', "módulo 8"),
    ("la r del estrato sin filtrar se distingue de cero",
     '_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]\n',
     '_b0, _b1 = _est["barrido"][0], _est["barrido"][-1]\n_b0["hi"] = -0.01\n', "módulo 11"),
    # Las guardas de la verificación independiente de la R2 (2026-12-17): lo que cada frase corregida afirma, atado al dato.
    ("el Olson se solapa con otro par que Bogotá y Cundinamarca",
     '_OL = m7["olson"]\n', '_OL = m7["olson"]\n_OL["par_solapado"] = ["Bogotá, D.C.", "Boyacá"]\n',
     "solo se pisan Bogotá y Cundinamarca"),
    ("el Olson deja de declarar el par que se pisa",
     '_OL = m7["olson"]\n', '_OL = m7["olson"]\n_OL["par_solapado"] = []\n', "solo se pisan Bogotá y Cundinamarca"),
    ("la desviación del puntaje medio de un quinto se dispara: los puntos sí formarían un embudo",
     '_sds = [q["sd"] for q in _tm["quintiles"]]\n', '_sds = [q["sd"] for q in _tm["quintiles"]]\n_sds[0] = 40.0\n',
     "la prosa del módulo 2 sobre el tamaño"),
    ("la banda ancha deja dentro al 100 % de las particiones de una escala",
     '_pb = [c["pct_en_banda"] for c in m8["curva"]]\n', '_pb = [c["pct_en_banda"] for c in m8["curva"]]\n_pb[2] = 100.0\n',
     "deja dentro a casi todas las particiones"),
    ("la banda ancha de 5 zonas deja de pasar de 1",
     '_c_hi = max(m8["curva"], key=lambda c: c["hi_sd"])\n', '_c_hi = max(m8["curva"], key=lambda c: c["hi_sd"])\n_c_hi["hi_sd"] = 0.9\n',
     "deja dentro a casi todas las particiones"),
    ("uno de los once que cambian entre tmap y GeoPandas desaparece de la lista",
     '_DPY = m6["desercion_py"]\n', '_DPY = m6["desercion_py"]\n_DPY["cambian"] = _DPY["cambian"][:-1]\n', "casi el mismo coropleto"),
    ("los datos pegados a un corte que no cambian dejan de existir (nada explicaría el ruido)",
     '_DPY = m6["desercion_py"]\n', '_DPY = m6["desercion_py"]\n_DPY["empates"]["n_por_ruido"] = 0\n', "casi el mismo coropleto"),
    ("la presencia vuelve a pintarse de un color que ninguna descripción sabe nombrar",
     "_dep_sin = []\n", '_PRES["colores"][0] = "#8a5a2b"\n_dep_sin = []\n', "ninguna descripción sabe cómo se llama ese color"),
    ("la base de la identidad del módulo 9 pasa a ser los 1 122 y no los municipios con estudiantes y mapa",
     '_base9 = {', 'm9["piezas"]["n_municipios"] = m8["n_municipios"]\n_base9 = {', "descomposición del módulo 9"),
]

# La copia vive en un directorio temporal: sus dos rutas relativas a
# `__file__` se fijan al árbol de verdad, y la salida va a `CAP3_DESTINO`.
RUTAS_DE_LA_COPIA = [
    ("RAIZ = pathlib.Path(__file__).resolve().parent.parent",
     f"RAIZ = pathlib.Path({str(RAIZ)!r})"),
]


def ensambla_en_copia(fuente: str, tmp: pathlib.Path) -> tuple[int, str]:
    for viejo, nuevo in RUTAS_DE_LA_COPIA:
        fuente = fuente.replace(viejo, nuevo)
    copia = tmp / "ensambla_cap3.py"
    copia.write_text(fuente, encoding="utf-8")
    entorno = dict(os.environ, CAP3_DESTINO=str(tmp / "salida.html"),
                   PYTHONPATH=str(RAIZ / "precalculo"))
    r = subprocess.run([sys.executable, str(copia)], cwd=RAIZ, env=entorno,
                       capture_output=True, text=True, timeout=600)
    return r.returncode, r.stdout + r.stderr


def main() -> int:
    if not CAPITULO.exists():
        sys.exit(f"PARADO: no existe {CAPITULO.relative_to(RAIZ)}; ensámblalo con ensambla_cap3.py")
    fuente = ENSAMBLADOR.read_text(encoding="utf-8")
    publicado_antes = CAPITULO.read_bytes()
    print("=== prueba_ensambla_cap3.py — las guardas de «Describir el mapa» ===")
    for viejo, _ in RUTAS_DE_LA_COPIA:
        if fuente.count(viejo) != 1:
            print(f"  MAL  la copia del ensamblador no se puede fijar al árbol: «{viejo}» "
                  f"aparece {fuente.count(viejo)} veces")
            return 1

    cazados, colados, inertes = 0, [], []
    with tempfile.TemporaryDirectory(prefix="prueba_ensambla_cap3_") as d:
        tmp = pathlib.Path(d)
        cod, sal = ensambla_en_copia(fuente, tmp)
        if cod != 0:
            print("  MAL  la copia del ensamblador SIN mutar no sale limpia; los mutantes no medirían nada")
            print("       " + sal[-400:].replace("\n", "\n       "))
            return 1
        print("  OK   control: la copia sin mutar ensambla limpia fuera de lo publicado")
        for nombre, viejo, nuevo, espera in MUTANTES:
            if fuente.count(viejo) != 1:
                inertes.append(nombre)
                print(f"  INERTE  «{nombre}»: la cadena a mutar aparece {fuente.count(viejo)} veces y debía ser 1")
                continue
            cod, sal = ensambla_en_copia(fuente.replace(viejo, nuevo), tmp)
            linea = next((l.strip() for l in sal.splitlines() if espera in l), None)
            if cod != 0 and linea:
                cazados += 1
                print(f"  OK   mutante «{nombre}» para el ensamblado: {linea[:90]}")
            else:
                colados.append(nombre)
                print(f"  MAL  mutante «{nombre}» NO para el ensamblado (código {cod}; "
                      f"la salida no dice «{espera}»)")
                print("       " + sal[-300:].replace("\n", "\n       "))

    intacto = CAPITULO.read_bytes() == publicado_antes
    if not intacto:
        print("  MAL  el capítulo publicado cambió durante los mutantes: CAP3_DESTINO no lo protegió")
    print("\n" + "=" * 70)
    print(f"  {cazados} de {len(MUTANTES)} mutantes paran el ensamblado"
          + (f" · {len(inertes)} inerte(s)" if inertes else "")
          + (f" · {len(colados)} colado(s)" if colados else ""))
    print("=" * 70)
    return 0 if (intacto and not colados and not inertes) else 1


if __name__ == "__main__":
    sys.exit(main())
