"""La Fórmula: la "tabla fija".

Cada fila son números que se llaman (se jalan) entre sí, y la "v" quiere decir que cada uno
vale al derecho y al revés. El 1er premio de Gana Más (al derecho o al revés) abre las filas
donde está, y los demás números de esas filas se juegan al día siguiente.
Con el Gana Más del 30 de noviembre sale la jugada del 1 de diciembre.
Solo se usa la tabla: ni otros días ni otros métodos.
"""

from __future__ import annotations


# Copiada tal cual de la tabla
_TABLA = """
01v06v09  02v52v75  03v35v36  04v14v85  05v15v45  08v38v47  12v13v14  16v19v18
17v27v37  23v24v34  26v29v36  29v26v39  46v49v56  49v46v59  67v79v86  89v79v87
""".split()

FILAS: list[list[str]] = [f.split("v") for f in _TABLA]

def par(n: str) -> str:
    """Un número y su inverso cuentan como uno: 52 y 25 -> "25"."""
    return min(n, n[::-1])


def abrir(primero: str) -> tuple[list[list[str]], list[str]]:
    """(filas donde está el número o su inverso, parejas que jalan esas filas sin contar la suya)."""
    filas = [f for f in FILAS if par(primero) in {par(x) for x in f}]
    jalan = list(dict.fromkeys(par(x) for f in filas for x in f if par(x) != par(primero)))
    return filas, jalan


def ordenar(primero: str) -> list[dict]:
    """Lo que jala el número, primero lo que más se repite: en las filas abiertas y luego en toda
    la tabla (en empate, en el orden de la tabla)."""
    filas, jalan = abrir(primero)
    def veces(k, grupo):
        return sum(k in {par(x) for x in f} for f in grupo)
    salida = [{"numero": k, "en_abiertas": veces(k, filas), "en_tabla": veces(k, FILAS)} for k in jalan]
    return sorted(salida, key=lambda x: (-x["en_abiertas"], -x["en_tabla"]))
