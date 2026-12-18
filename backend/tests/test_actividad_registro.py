"""
Tests del registro de actividad: cada creación, edición y anulación de una
operación deja una fila en operaciones_actividad con el usuario que la hizo.

Se ejercitan los servicios y los endpoints reales contra la BD de test.
"""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from app.api.operaciones import actualizar_operacion, anular_operacion
from app.models import AccionActividad, Operacion, OperacionActividad
from app.schemas.operacion import (
    DistribucionCreate,
    GastoCreate,
    IngresoCreate,
    OperacionUpdate,
    RetiroCreate,
)
from app.services.operacion_service import (
    crear_distribucion,
    crear_gasto,
    crear_ingreso,
    crear_retiro,
)


def _actividades(db_session, operacion_id):
    return (
        db_session.query(OperacionActividad)
        .filter(OperacionActividad.operacion_id == operacion_id)
        .order_by(OperacionActividad.created_at)
        .all()
    )


@pytest.fixture
def ingreso(db_session, usuario_test, areas_test):
    data = IngresoCreate(
        monto_original=Decimal("5000"),
        moneda_original="UYU",
        tipo_cambio=Decimal("40.00"),
        fecha=date.today(),
        localidad="Montevideo",
        area_id=areas_test["Jurídica"].id,
        cliente="Cliente Actividad",
        descripcion="Ingreso actividad",
    )
    return crear_ingreso(db_session, data, usuario_test.id)


class TestRegistroCreacion:

    def test_ingreso_registra_crear(self, db_session, usuario_test, ingreso):
        actividades = _actividades(db_session, ingreso.id)
        assert len(actividades) == 1
        assert actividades[0].accion == AccionActividad.CREAR.value
        assert actividades[0].usuario_id == usuario_test.id

    def test_gasto_registra_crear(self, db_session, usuario_test, areas_test):
        data = GastoCreate(
            monto_original=Decimal("1200"),
            moneda_original="UYU",
            tipo_cambio=Decimal("40.00"),
            fecha=date.today(),
            localidad="Mercedes",
            area_id=areas_test["Contable"].id,
            proveedor="Proveedor Actividad",
            descripcion="Gasto actividad",
        )
        operacion = crear_gasto(db_session, data, usuario_test.id)

        actividades = _actividades(db_session, operacion.id)
        assert [a.accion for a in actividades] == [AccionActividad.CREAR.value]

    def test_retiro_registra_crear(self, db_session, usuario_test):
        data = RetiroCreate(
            monto_usd=Decimal("1000"),
            tipo_cambio=Decimal("40.00"),
            fecha=date.today(),
            localidad="Montevideo",
            descripcion="Retiro actividad",
        )
        operacion = crear_retiro(db_session, data, usuario_test.id)

        actividades = _actividades(db_session, operacion.id)
        assert [a.accion for a in actividades] == [AccionActividad.CREAR.value]

    def test_distribucion_registra_crear(self, db_session, usuario_test, socios_test):
        data = DistribucionCreate(
            tipo_cambio=Decimal("40.00"),
            fecha=date.today(),
            localidad="Montevideo",
            descripcion="Distribución actividad",
            bruno_usd=Decimal("500"),
        )
        operacion = crear_distribucion(db_session, data, usuario_test.id)

        actividades = _actividades(db_session, operacion.id)
        assert [a.accion for a in actividades] == [AccionActividad.CREAR.value]

    def test_si_falla_la_creacion_no_queda_registro(self, db_session, usuario_test, socios_test):
        """Atomicidad: un error a mitad de camino descarta operación y registro."""
        data = DistribucionCreate(
            tipo_cambio=Decimal("40.00"),
            fecha=date.today(),
            localidad="Montevideo",
            descripcion="Distribución que falla",
            bruno_usd=Decimal("500"),
        )
        antes = db_session.query(OperacionActividad).count()

        with patch(
            "app.services.operacion_service.DistribucionDetalle",
            side_effect=RuntimeError("falla simulada"),
        ):
            with pytest.raises(RuntimeError):
                crear_distribucion(db_session, data, usuario_test.id)

        assert db_session.query(OperacionActividad).count() == antes
        assert (
            db_session.query(Operacion)
            .filter(Operacion.descripcion == "DISTRIBUCIÓN QUE FALLA")
            .count() == 0
        )


class TestRegistroEdicionYAnulacion:

    def test_editar_registra_editar(self, db_session, usuario_test, ingreso):
        actualizar_operacion(
            str(ingreso.id),
            OperacionUpdate(descripcion="Descripción corregida"),
            db_session,
            usuario_test,
        )

        acciones = [a.accion for a in _actividades(db_session, ingreso.id)]
        assert acciones == [AccionActividad.CREAR.value, AccionActividad.EDITAR.value]

    def test_editar_sin_cambios_no_registra(self, db_session, usuario_test, ingreso):
        actualizar_operacion(str(ingreso.id), OperacionUpdate(), db_session, usuario_test)

        acciones = [a.accion for a in _actividades(db_session, ingreso.id)]
        assert acciones == [AccionActividad.CREAR.value]

    def test_anular_registra_anular(self, db_session, usuario_test, ingreso):
        anular_operacion(str(ingreso.id), db_session, usuario_test)

        actividades = _actividades(db_session, ingreso.id)
        assert [a.accion for a in actividades] == [
            AccionActividad.CREAR.value,
            AccionActividad.ANULAR.value,
        ]
        assert actividades[-1].usuario_id == usuario_test.id


class TestQuienCargo:
    """El listado de operaciones informa quién cargó cada una (solo lectura)."""

    def test_devuelve_nombre_de_quien_creo(self, db_session, usuario_test, ingreso):
        from app.services.actividad_service import nombres_de_quien_cargo
        db_session.flush()
        assert nombres_de_quien_cargo(db_session, [ingreso.id]) == {ingreso.id: usuario_test.nombre}

    def test_edicion_no_cambia_quien_cargo(self, db_session, usuario_test, ingreso):
        from app.models import Usuario
        from app.services.actividad_service import nombres_de_quien_cargo, registrar_actividad
        otro = Usuario(email="otro.editor@test.com", nombre="Otro Editor", es_socio=False)
        db_session.add(otro)
        db_session.flush()
        registrar_actividad(db_session, ingreso.id, otro.id, AccionActividad.EDITAR)
        db_session.flush()
        assert nombres_de_quien_cargo(db_session, [ingreso.id]) == {ingreso.id: usuario_test.nombre}

    def test_operacion_sin_registro_queda_fuera(self, db_session):
        import uuid
        from app.services.actividad_service import nombres_de_quien_cargo
        assert nombres_de_quien_cargo(db_session, [uuid.uuid4()]) == {}
        assert nombres_de_quien_cargo(db_session, []) == {}

    def test_listado_incluye_cargado_por(self, db_session, usuario_test, ingreso):
        from app.api.operaciones import get_operaciones
        db_session.flush()
        filas = get_operaciones(db=db_session, limit=100, current_user=usuario_test,
                                fecha_desde=None, fecha_hasta=None, localidad=None)
        fila = next(f for f in filas if f["id"] == str(ingreso.id))
        assert fila["cargado_por"] == usuario_test.nombre


class TestListadoFiltrado:
    """GET /api/operaciones acepta filtros opcionales de fecha y localidad."""

    def _crear(self, db_session, usuario_test, areas_test, fecha, localidad):
        data = IngresoCreate(
            monto_original=Decimal("1000"), moneda_original="UYU", tipo_cambio=Decimal("40.00"),
            fecha=fecha, localidad=localidad, area_id=areas_test["Jurídica"].id,
            cliente="Cliente filtro", descripcion="Ingreso filtro",
        )
        return crear_ingreso(db_session, data, usuario_test.id)

    def test_filtra_por_fecha_y_localidad(self, db_session, usuario_test, areas_test):
        from app.api.operaciones import get_operaciones
        dentro = self._crear(db_session, usuario_test, areas_test, date(2026, 3, 10), "Mercedes")
        otra_loc = self._crear(db_session, usuario_test, areas_test, date(2026, 3, 11), "Montevideo")
        fuera = self._crear(db_session, usuario_test, areas_test, date(2026, 4, 2), "Mercedes")
        db_session.flush()
        filas = get_operaciones(db=db_session, limit=100, current_user=usuario_test,
                                fecha_desde=date(2026, 3, 1), fecha_hasta=date(2026, 3, 31), localidad="Mercedes")
        ids = {f["id"] for f in filas}
        assert str(dentro.id) in ids
        assert str(otra_loc.id) not in ids
        assert str(fuera.id) not in ids

    def test_sin_filtros_devuelve_todo_como_antes(self, db_session, usuario_test, areas_test):
        from app.api.operaciones import get_operaciones
        a = self._crear(db_session, usuario_test, areas_test, date(2026, 3, 10), "Mercedes")
        b = self._crear(db_session, usuario_test, areas_test, date(2025, 1, 5), "Montevideo")
        db_session.flush()
        ids = {f["id"] for f in get_operaciones(db=db_session, limit=100, current_user=usuario_test,
                                                fecha_desde=None, fecha_hasta=None, localidad=None)}
        assert {str(a.id), str(b.id)} <= ids

    def test_localidad_todas_no_filtra(self, db_session, usuario_test, areas_test):
        from app.api.operaciones import get_operaciones
        a = self._crear(db_session, usuario_test, areas_test, date(2026, 3, 10), "Mercedes")
        b = self._crear(db_session, usuario_test, areas_test, date(2026, 3, 10), "Montevideo")
        db_session.flush()
        ids = {f["id"] for f in get_operaciones(db=db_session, limit=100, current_user=usuario_test,
                                                fecha_desde=None, fecha_hasta=None, localidad="Todas")}
        assert {str(a.id), str(b.id)} <= ids


class TestListadoTotales:
    """El listado expone los totales convertidos (únicos válidos multi-moneda)."""

    def test_distribucion_solo_en_dolares_tiene_total_en_pesos(self, db_session, usuario_test):
        from app.api.operaciones import get_operaciones
        data = DistribucionCreate(
            fecha=date(2026, 3, 31), tipo_cambio=Decimal("40.00"), localidad="Montevideo",
            descripcion="Distribución en dólares", agustina_usd=Decimal("100"),
        )
        op = crear_distribucion(db_session, data, usuario_test.id)
        db_session.flush()
        fila = next(f for f in get_operaciones(db=db_session, limit=100, current_user=usuario_test,
                                               fecha_desde=None, fecha_hasta=None, localidad=None)
                    if f["id"] == str(op.id))
        assert fila["monto_uyu"] == 0
        assert fila["total_dolarizado"] == 100.0
        assert fila["total_pesificado"] == 4000.0
