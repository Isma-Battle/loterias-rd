"""Real Día: de los tres premios de la Quiniela Real salen dos números para ese mismo día
(se juegan en los sorteos que vienen después de la Real).

    20 30 15  ->  20 + 30 = 50   y   20 + 15 = 35
Si una suma pasa de 99 (tres cifras), se le quita la cifra del medio: 110 -> 10, 198 -> 18.
Cada número se juega con su inverso y, además, con su equivalente (0=5, 1=6, 2=7, 3=8, 4=9):
    51 -> 06
"""

from __future__ import annotations

import re

# Sorteos que salen antes que la Quiniela Real (12:55 p. m.), y ella misma: ahí no se puede jugar
_ANTES = re.compile(r"\bAM\b|12:00 PM|12:30")
_ANTES_NOMBRES = {"Quiniela Real", "La Primera Día", "King Lottery Día", "Nueva Yol Real"}


def despues_de_la_real(loteria: str) -> bool:
    return loteria not in _ANTES_NOMBRES and not _ANTES.search(loteria)


# 0 = 5, 1 = 6, 2 = 7, 3 = 8, 4 = 9 (en los dos sentidos)
_EQUIVALE = str.maketrans("0123456789", "5678901234")


def equivalente(n: str) -> str:
    """Cada cifra por su equivalente: "51" -> "06"."""
    return n.translate(_EQUIVALE)


def sumar(a: str, b: str) -> str:
    total = str(int(a) + int(b)).zfill(2)
    return total[0] + total[-1] if len(total) == 3 else total


def sumas(premios) -> list[dict]:
    """1ra + 2da y 1ra + 3ra, con la suma completa y el número que queda."""
    primero, segundo, tercero = premios[:3]
    return [{"a": a, "b": b, "total": int(a) + int(b), "numero": sumar(a, b)}
            for a, b in ((primero, segundo), (primero, tercero))]


def numeros(premios) -> list[str]:
    """("20", "30", "15") -> ["50", "35"]."""
    return list(dict.fromkeys(x["numero"] for x in sumas(premios)))
