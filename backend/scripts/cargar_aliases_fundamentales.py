#!/usr/bin/env python3
"""
Carga aliases coloquiales para las normas jurídicas más buscadas en Uruguay.

Idempotente: usa ON CONFLICT (alias) DO NOTHING. Los aliases existentes no se
tocan ni se duplican.

Uso:
    cd ~/cfo-inteligente/backend && source venv/bin/activate
    python scripts/cargar_aliases_fundamentales.py

Cada entrada del mapping declara (tipo_norma, numero) y una lista de strings
sin normalizar; el script normaliza cada alias usando `normalize_alias_value`
del modelo (UPPER + sin tildes + sin no-alfanuméricos) antes de insertar, para
ser consistente con el campo UNIQUE y con `resolver_alias`.

Ajustes respecto al pedido original (con justificación en el reporte):
  - "código civil" y "cc" → Ley 917/1868 (CC real), no 16.603 (que es solo
    una modificación).  "16603" se mantiene apuntando a 16.603.
  - "código de comercio" → Ley 817/1865 (aprobación del Código de Comercio).
  - "propiedad horizontal" → Ley 10.751/1946 (Ley de PH real), no 8.733 que
    era "Promesa de enajenación de inmuebles a plazos".
"""
from __future__ import annotations

import os
import sys
from typing import List, Tuple

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from dotenv import load_dotenv

# Permitir `from app...`
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.ley_alias import normalize_alias_value  # noqa: E402

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente",
)


# (tipo_norma, numero, [aliases en texto natural])
ALIASES: List[Tuple[str, int, List[str]]] = [
    # ─── Códigos ──────────────────────────────────────────────────────────
    # Código Civil: la 917/1868 aprobó el CC. La 16603 es una modificación
    # posterior. Apuntamos los aliases coloquiales al CC real (917); el
    # numérico 16603 se carga aparte sobre 16603 para resolución directa.
    ("LEY", 917, ["código civil", "cc"]),
    ("LEY", 16603, ["16603"]),

    ("LEY", 15982, ["código general del proceso", "cgp", "15982"]),
    ("LEY", 9155, ["código penal", "cp", "9155"]),

    # Código de Comercio: 817/1865 (aprobación). El brief no traía número.
    ("LEY", 817, ["código de comercio"]),

    ("LEY", 19293, ["código del proceso penal", "cpp", "nuevo cpp", "19293"]),
    ("DECRETO_LEY", 14306, ["código tributario", "14306"]),

    # ─── Leyes fundamentales ─────────────────────────────────────────────
    (
        "LEY",
        16060,
        ["ley de sociedades comerciales", "sociedades comerciales", "lsc", "16060"],
    ),
    (
        "LEY",
        19889,
        ["luc", "ley de urgente consideración", "urgente consideración", "19889"],
    ),
    (
        "LEY",
        18331,
        ["protección de datos", "datos personales", "habeas data", "18331"],
    ),
    ("LEY", 17060, ["ley cristal", "anticorrupción", "17060"]),
    (
        "LEY",
        17250,
        ["defensa del consumidor", "relaciones de consumo", "consumidor", "17250"],
    ),
    ("LEY", 16074, ["accidentes de trabajo", "accidentes laborales", "16074"]),
    ("LEY", 18251, ["tercerización", "subcontratación", "18251"]),

    # Propiedad Horizontal: brief decía 8.733 pero esa ley es de promesa de
    # enajenación. La verdadera Ley de Propiedad Horizontal es la 10.751/1946.
    ("LEY", 10751, ["propiedad horizontal", "10751"]),

    (
        "DECRETO_LEY",
        14219,
        ["arrendamientos urbanos", "arrendamientos", "14219"],
    ),
    (
        "LEY",
        19580,
        ["violencia de género", "violencia basada en género", "19580"],
    ),
    ("LEY", 19075, ["matrimonio igualitario", "19075"]),
    (
        "LEY",
        17823,
        ["código de la niñez", "niñez y adolescencia", "cna", "17823"],
    ),
    (
        "LEY",
        18387,
        [
            "concursos",
            "liquidación judicial",
            "reorganización empresarial",
            "18387",
        ],
    ),
    ("LEY", 17940, ["libertad sindical", "17940"]),
    (
        "LEY",
        18572,
        ["proceso laboral", "abreviación procesal laboral", "18572"],
    ),
    ("LEY", 10449, ["consejos de salarios", "10449"]),
    ("LEY", 18083, ["reforma tributaria", "irpf", "irae", "18083"]),
    ("LEY", 16906, ["promoción de inversiones", "inversiones", "16906"]),
    (
        "LEY",
        15750,
        ["ley orgánica judicatura", "organización tribunales", "15750"],
    ),
    ("LEY", 18246, ["unión concubinaria", "concubinato", "18246"]),
]


SELECT_NORMA = text(
    """
    SELECT id, nombre
    FROM normas
    WHERE tipo_norma = :tipo_norma
      AND numero = :numero
      AND deleted_at IS NULL
      AND nombre IS NOT NULL
      AND nombre <> ''
    ORDER BY anio ASC
    LIMIT 1
    """
)

INSERT_ALIAS = text(
    """
    INSERT INTO ley_aliases (alias, norma_id)
    VALUES (:alias, :norma_id)
    ON CONFLICT (alias) DO NOTHING
    RETURNING id
    """
)


def main() -> int:
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    total_intentados = 0
    total_insertados = 0
    total_normas_no_encontradas = 0
    total_aliases_vacios = 0
    detalle_normas_no_encontradas: List[Tuple[str, int]] = []

    print(f"Conectado a: {DATABASE_URL.split('@')[-1]}")
    print(f"Procesando {len(ALIASES)} normas...\n")

    for tipo_norma, numero, aliases_raw in ALIASES:
        row = session.execute(
            SELECT_NORMA, {"tipo_norma": tipo_norma, "numero": numero}
        ).first()

        if row is None:
            total_normas_no_encontradas += 1
            detalle_normas_no_encontradas.append((tipo_norma, numero))
            print(f"  ⚠  {tipo_norma} {numero} → no encontrada en normas, salteando")
            continue

        norma_id, nombre = row
        insertados_aqui = 0
        omitidos_aqui = 0

        for alias_raw in aliases_raw:
            total_intentados += 1
            alias_normalizado = normalize_alias_value(alias_raw)
            if not alias_normalizado:
                total_aliases_vacios += 1
                continue

            result = session.execute(
                INSERT_ALIAS,
                {"alias": alias_normalizado, "norma_id": norma_id},
            ).first()
            if result is not None:
                insertados_aqui += 1
                total_insertados += 1
            else:
                omitidos_aqui += 1

        session.commit()

        nombre_corto = (nombre or "")[:55]
        print(
            f"  ✓ {tipo_norma} {numero:>6} ({nombre_corto:<55}) "
            f"insert={insertados_aqui} skip={omitidos_aqui}"
        )

    session.close()

    total_existentes_o_duplicados = total_intentados - total_insertados - total_aliases_vacios

    print()
    print("=" * 72)
    print(f"Aliases intentados:                 {total_intentados}")
    print(f"Aliases insertados:                 {total_insertados}")
    print(f"Aliases ya existentes (ON CONFLICT): {total_existentes_o_duplicados}")
    print(f"Aliases vacíos tras normalizar:     {total_aliases_vacios}")
    print(f"Normas no encontradas:              {total_normas_no_encontradas}")
    if detalle_normas_no_encontradas:
        for tipo_norma, numero in detalle_normas_no_encontradas:
            print(f"    · {tipo_norma} {numero}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
