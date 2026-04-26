"""
Carga masiva de resoluciones URCDP desde data/urcdp/normativa_texto/ a la BD.

Extrae tipo/subtipo del nombre de archivo y numero/fecha/anio del texto.
Inserta en lotes de 100 con commit por lote para no perder el progreso si falla.
"""
import re
import sys
from datetime import date
from pathlib import Path

# Permitir 'from app...' al ejecutar como script
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.models.resolucion_urcdp import ResolucionURCDP


DB_URL = "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente"
DATA_DIR = Path(__file__).resolve().parents[2] / "data" / "urcdp" / "normativa_texto"
URL_BASE = "https://www.gub.uy/unidad-reguladora-control-datos-personales/institucional/normativa/"
BATCH_SIZE = 100

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
    "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
    "setiembre": 9, "septiembre": 9,
    "octubre": 10, "noviembre": 11, "diciembre": 12,
}

# "DICTAMEN N° 10/2019", "Dictamen N° 10/019", "RESOLUCIÓN N°: 100/014"
RE_NUMERO = re.compile(
    r"(?:DICTAMEN|DICTAMINA|RESOLUCI[ÓO]N|RESUELVE|INFORME)\s*N\s*[°ºo]\s*:?\s*(\d{1,4}\s*/\s*\d{2,4})",
    re.IGNORECASE,
)
RE_FECHA = re.compile(
    r"Montevideo,\s*(\d{1,2})\s*de\s*([A-Za-zñÑ]+)\s*de\s*(\d{4})",
    re.IGNORECASE,
)


def detectar_tipo(nombre: str) -> str:
    n = nombre.lower()
    if "dictamen" in n:
        return "DICTAMEN"
    if "informe" in n:
        return "INFORME"
    return "RESOLUCION"


def detectar_subtipo(nombre: str) -> str | None:
    n = nombre.lower()
    for clave in ("denuncia", "consulta", "transferencia", "recurso"):
        if clave in n:
            return clave
    return None


def extraer_numero(texto: str) -> str | None:
    m = RE_NUMERO.search(texto)
    if not m:
        return None
    raw = re.sub(r"\s+", "", m.group(1))
    return raw[:50]


def extraer_fecha(texto: str) -> date | None:
    m = RE_FECHA.search(texto)
    if not m:
        return None
    dia, mes_str, anio = m.groups()
    mes = MESES.get(mes_str.lower())
    if not mes:
        return None
    try:
        return date(int(anio), mes, int(dia))
    except ValueError:
        return None


def confirmar_truncate() -> bool:
    resp = input("La tabla resoluciones_urcdp tiene datos. ¿Truncar antes de cargar? [s/N]: ")
    return resp.strip().lower() == "s"


def main() -> int:
    if not DATA_DIR.is_dir():
        print(f"ERROR: directorio no encontrado: {DATA_DIR}")
        return 1

    archivos = sorted(DATA_DIR.glob("*.txt"))
    total = len(archivos)
    if not total:
        print(f"No hay .txt en {DATA_DIR}")
        return 0

    engine = create_engine(DB_URL)

    with Session(engine) as session:
        existentes = session.scalar(select(func.count()).select_from(ResolucionURCDP))
        if existentes:
            print(f"Tabla con {existentes} registros existentes.")
            if not confirmar_truncate():
                print("Abortando para evitar duplicados.")
                return 0
            session.execute(ResolucionURCDP.__table__.delete())
            session.commit()
            print("Tabla truncada.")

        print(f"Cargando {total} archivos desde {DATA_DIR}...")

        insertados = 0
        con_fecha = 0
        con_numero = 0
        errores: list[tuple[str, str]] = []
        lote: list[ResolucionURCDP] = []

        for idx, archivo in enumerate(archivos, start=1):
            try:
                texto = archivo.read_text(encoding="utf-8", errors="replace")
                nombre = archivo.name
                stem = archivo.stem

                numero = extraer_numero(texto)
                fecha = extraer_fecha(texto)

                resolucion = ResolucionURCDP(
                    numero=numero,
                    anio=fecha.year if fecha else None,
                    fecha=fecha,
                    tipo=detectar_tipo(nombre),
                    subtipo=detectar_subtipo(nombre),
                    organismo_denunciado=None,
                    tema=None,
                    resultado=None,
                    texto_completo=texto,
                    fuente_url=URL_BASE + stem,
                    archivo_origen=nombre,
                )
                lote.append(resolucion)

                if numero:
                    con_numero += 1
                if fecha:
                    con_fecha += 1
            except Exception as e:
                errores.append((archivo.name, str(e)))
                continue

            if len(lote) >= BATCH_SIZE:
                session.add_all(lote)
                session.commit()
                insertados += len(lote)
                lote = []
                if idx % 100 == 0 or idx == total:
                    print(f"  [{idx}/{total}] insertados={insertados} fecha={con_fecha} numero={con_numero}")

        if lote:
            session.add_all(lote)
            session.commit()
            insertados += len(lote)

    print()
    print("=" * 60)
    print(f"Total archivos:    {total}")
    print(f"Insertados:        {insertados}")
    print(f"Con fecha:         {con_fecha}")
    print(f"Con número:        {con_numero}")
    print(f"Errores:           {len(errores)}")
    if errores:
        print("Primeros 5 errores:")
        for nombre, err in errores[:5]:
            print(f"  - {nombre}: {err}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
