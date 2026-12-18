"""GET /api/metricas/operaciones-grafico: totales convertidos por operación."""
from datetime import date
from decimal import Decimal

from app.api.metricas import get_operaciones_grafico
from app.schemas.operacion import DistribucionCreate
from app.services.operacion_service import crear_distribucion


def test_distribucion_en_dolares_trae_total_en_pesos(db_session, usuario_test):
    op = crear_distribucion(db_session, DistribucionCreate(
        fecha=date(2026, 6, 30), tipo_cambio=Decimal("40.00"), localidad="Montevideo",
        descripcion="Distribución USD", bruno_usd=Decimal("50"), bruno_uyu=Decimal("1000"),
    ), usuario_test.id)
    db_session.flush()
    datos = get_operaciones_grafico(fecha_desde=date(2026, 6, 1), fecha_hasta=date(2026, 6, 30),
                                    localidad=None, db=db_session, current_user=usuario_test)
    fila = next(f for f in datos["operaciones"] if f["tipo_operacion"] == "distribucion" and f["fecha"] == "2026-06-30")
    assert fila["total_pesificado"] == 3000.0   # 1000 + 50 × 40
    assert fila["total_dolarizado"] == 75.0     # 50 + 1000 / 40
    assert op.id is not None
