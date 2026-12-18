"""
Fidelidad de cifras del CFO AI: toda cifra de una respuesta tiene que estar
en los datos que recibió la IA.

La IA no calcula nada: narra lo que PostgreSQL y Python le entregan. Este
módulo lo verifica de forma mecánica, sin IA: extrae los números del texto de
la respuesta y busca cada uno entre los números de los datos. Lo usan el
script de evaluación (scripts/eval_cfo_narrativa.py) y el test que revisa los
ejemplos del prompt narrativo.

Criterio de coincidencia: una cifra escrita con k decimales coincide con un
dato si es ese dato redondeado a k decimales ("$462.276.334" ↔ 462276334.4;
"33,0 %" ↔ 33.04). Redondear más ("$462M", "12,2 millones") NO coincide: el
prompt exige la cifra exacta. El signo no se compara ("caída de $2.200.000"
↔ -2200000), porque el texto lo expresa con palabras.

Se ignoran años (1990-2100) y enteros chicos sin $ ni % (1 a 12: meses,
"top 3", "5 socios"), que no son cifras financieras.
"""

import re
from dataclasses import dataclass, field

# Número en un texto: con separador de miles (1.234.567,5) o simple (44,1 / 44.1 / 2025).
# No precedido por letras ni "/" (Q1, T3, la fecha 18/12) ni seguido de "/".
# Sí puede seguir una letra: "$462M" se extrae como 462 y no coincide.
_NUMERO = re.compile(
    r"(?<![\w/])(?P<signo>[-+−])?\s?(?P<num>\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:[.,]\d+)?)(?![\d/])"
)


@dataclass(frozen=True)
class Cifra:
    texto: str
    valor: float
    decimales: int
    es_monto: bool
    es_porcentaje: bool


@dataclass
class Resultado:
    cifras: list = field(default_factory=list)
    no_encontradas: list = field(default_factory=list)

    @property
    def fiel(self) -> bool:
        return not self.no_encontradas


def _valor_es(num: str) -> tuple[float, int]:
    """Número escrito en formato uruguayo → (valor, decimales)."""
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", num):
        entero, _, dec = num.partition(",")
        return float(entero.replace(".", "") + ("." + dec if dec else "")), len(dec)
    if "," in num:
        entero, dec = num.split(",")
        return float(f"{entero}.{dec}"), len(dec)
    if "." in num:  # "44.1": decimal con punto (no son miles: no hay grupos de 3)
        entero, dec = num.split(".")
        return float(num), len(dec)
    return float(num), 0


def extraer_cifras(texto: str) -> list[Cifra]:
    """Cifras financieras de una respuesta (formato uruguayo)."""
    cifras = []
    for m in _NUMERO.finditer(texto or ""):
        num = m.group("num")
        valor, decimales = _valor_es(num)
        antes = texto[max(0, m.start() - 4):m.start()]
        despues = texto[m.end():m.end() + 2]
        es_monto = "$" in antes
        es_porcentaje = despues.lstrip().startswith("%")
        if not es_monto and not es_porcentaje:
            if decimales == 0 and (1990 <= valor <= 2100 or valor <= 12):
                continue
        cifras.append(Cifra(m.group(0).strip(), valor, decimales, es_monto, es_porcentaje))
    return cifras


def valores_de_datos(*fuentes) -> set[float]:
    """Todos los números que aparecen en los datos (texto, JSON o estructuras).

    Un número con grupos de 3 tras un punto ("1.234") es ambiguo entre
    formatos, así que se guardan las dos lecturas.
    """
    valores: set[float] = set()

    def agregar(obj):
        if isinstance(obj, bool) or obj is None:
            return
        if isinstance(obj, (int, float)):
            valores.add(float(obj))
        elif isinstance(obj, dict):
            for v in obj.values():
                agregar(v)
        elif isinstance(obj, (list, tuple, set)):
            for v in obj:
                agregar(v)
        else:
            for m in _NUMERO.finditer(str(obj)):
                num = m.group("num")
                valores.add(_valor_es(num)[0])
                if re.fullmatch(r"\d+\.\d+", num):
                    valores.add(float(num))

    for fuente in fuentes:
        agregar(fuente)
    return valores


def coincide(cifra: Cifra, valores: set[float]) -> bool:
    tolerancia = 0.5 * 10 ** (-cifra.decimales) + 1e-9
    return any(abs(abs(cifra.valor) - abs(v)) <= tolerancia for v in valores)


def verificar_respuesta(respuesta: str, *fuentes) -> Resultado:
    """¿Cada cifra de la respuesta está en los datos? (ver criterio arriba)."""
    valores = valores_de_datos(*fuentes)
    res = Resultado(cifras=extraer_cifras(respuesta))
    res.no_encontradas = [c for c in res.cifras if not coincide(c, valores)]
    return res
