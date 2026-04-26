"""
Mejora extracción de número y año en resoluciones_urcdp inferiendo del nombre de archivo.

Reglas:
- Trailing dígitos del archivo (ej: dictamen-n-10019 → "10019")
- Si len ≥ 4: últimos 3 dígitos son año-suffix, resto es número → "10/019", anio 2019
- Si len 2-3: solo año (sin número)
- Año válido: 2008-2026

Solo escribe campos NULL — nunca sobreescribe datos existentes.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.models.resolucion_urcdp import ResolucionURCDP


DB_URL = "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente"
ANIO_MIN, ANIO_MAX = 2008, 2026

RE_DIGITS_ARCHIVO = re.compile(r"n-(\d+)")
RE_NUM_SLASH = re.compile(r"^(\d+)\s*/\s*(\d{2,4})$")


def _anio_valido(a: int) -> bool:
    return ANIO_MIN <= a <= ANIO_MAX


def _suffix_a_anio(suf: str) -> int | None:
    if len(suf) == 4:
        anio = int(suf)
    else:
        anio = 2000 + int(suf)
    return anio if _anio_valido(anio) else None


def inferir_de_archivo(nombre: str) -> tuple[str | None, int | None]:
    m = RE_DIGITS_ARCHIVO.search(nombre)
    if not m:
        return None, None
    digits = m.group(1)
    if len(digits) >= 4:
        suf, prefix = digits[-3:], digits[:-3]
        anio = _suffix_a_anio(suf)
        if anio is None:
            return None, None
        numero = f"{int(prefix)}/{suf}"
        return numero, anio
    if len(digits) in (2, 3):
        return None, _suffix_a_anio(digits)
    return None, None


def anio_desde_numero(numero: str) -> int | None:
    m = RE_NUM_SLASH.match(numero.strip())
    if not m:
        return None
    return _suffix_a_anio(m.group(2))


def _stats(session: Session) -> tuple[int, int, int, int]:
    total = session.scalar(select(func.count()).select_from(ResolucionURCDP)) or 0
    con_fecha = session.scalar(
        select(func.count()).select_from(ResolucionURCDP).where(ResolucionURCDP.fecha.is_not(None))
    ) or 0
    con_num = session.scalar(
        select(func.count()).select_from(ResolucionURCDP).where(ResolucionURCDP.numero.is_not(None))
    ) or 0
    con_anio = session.scalar(
        select(func.count()).select_from(ResolucionURCDP).where(ResolucionURCDP.anio.is_not(None))
    ) or 0
    return total, con_fecha, con_num, con_anio


def main() -> int:
    engine = create_engine(DB_URL)
    with Session(engine) as session:
        total, fecha_a, num_a, anio_a = _stats(session)
        print(f"ANTES   total={total}  fecha={fecha_a}  numero={num_a}  anio={anio_a}")

        upd_num = 0
        upd_anio = 0
        no_inferidos: list[str] = []

        # 1. numero IS NULL → inferir número (y año) del archivo
        rows = session.scalars(
            select(ResolucionURCDP).where(ResolucionURCDP.numero.is_(None))
        ).all()
        for r in rows:
            num_inf, anio_inf = inferir_de_archivo(r.archivo_origen)
            if num_inf and r.numero is None:
                r.numero = num_inf
                upd_num += 1
            if anio_inf and r.anio is None:
                r.anio = anio_inf
                upd_anio += 1
            if num_inf is None and anio_inf is None:
                no_inferidos.append(r.archivo_origen)
        session.commit()

        # 2. anio IS NULL pero numero IS NOT NULL → del numero
        rows = session.scalars(
            select(ResolucionURCDP).where(
                ResolucionURCDP.anio.is_(None),
                ResolucionURCDP.numero.is_not(None),
            )
        ).all()
        for r in rows:
            anio = anio_desde_numero(r.numero)
            if anio and r.anio is None:
                r.anio = anio
                upd_anio += 1
        session.commit()

        # 3. anio IS NULL y numero IS NULL → último intento solo año
        rows = session.scalars(
            select(ResolucionURCDP).where(
                ResolucionURCDP.anio.is_(None),
                ResolucionURCDP.numero.is_(None),
            )
        ).all()
        for r in rows:
            _, anio = inferir_de_archivo(r.archivo_origen)
            if anio and r.anio is None:
                r.anio = anio
                upd_anio += 1
        session.commit()

        total, fecha_d, num_d, anio_d = _stats(session)
        print(f"DESPUÉS total={total}  fecha={fecha_d}  numero={num_d}  anio={anio_d}")
        print(f"Actualizados: numero +{upd_num}  anio +{upd_anio}")
        if no_inferidos:
            print(f"Sin inferir ({len(no_inferidos)}): {no_inferidos[:5]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
