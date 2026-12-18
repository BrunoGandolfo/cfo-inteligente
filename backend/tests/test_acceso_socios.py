"""
Datos financieros del estudio entero: solo socios.

Que la pantalla no se muestre a colaboradores no alcanza; el servidor tiene
que negarlos (403). Se prueba por HTTP reemplazando solo get_current_user, así
corre el control real (get_current_socio) y no una copia.
"""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient

from app.core.database import get_db
from app.core.security import get_current_socio, get_current_user
from app.main import app

SOLO_SOCIOS = [
    ("GET", "/api/metricas/dashboard?fecha_desde=2026-06-01&fecha_hasta=2026-06-30"),
    ("GET", "/api/metricas/operaciones-grafico?fecha_desde=2026-06-01&fecha_hasta=2026-06-30"),
    ("GET", "/api/operaciones/export-excel?fecha_desde=2026-06-01&fecha_hasta=2026-06-30"),
    ("POST", "/api/cfo/ask-stream"),
]
# ask-stream llamaría a Claude con un socio: para socios se prueban los demás.
SOCIO_PUEDE = SOLO_SOCIOS[:3]


def _usuario(es_socio):
    return SimpleNamespace(id="00000000-0000-0000-0000-000000000001", email="x@test.uy",
                           nombre="Test", es_socio=es_socio, activo=True)


@pytest.fixture
def cliente(db_session):
    def con(usuario):
        app.dependency_overrides[get_db] = lambda: db_session
        if usuario is not None:
            app.dependency_overrides[get_current_user] = lambda: usuario
        return TestClient(app)
    yield con
    app.dependency_overrides.clear()


class TestDependencia:
    def test_socio_pasa(self):
        socio = _usuario(True)
        assert get_current_socio(socio) is socio

    def test_colaborador_403(self):
        with pytest.raises(HTTPException) as e:
            get_current_socio(_usuario(False))
        assert e.value.status_code == 403


@pytest.mark.parametrize("metodo,url", SOLO_SOCIOS)
def test_colaborador_recibe_403(cliente, metodo, url):
    r = cliente(_usuario(False)).request(metodo, url, json={"pregunta": "¿Cuánto retiró cada socio?"})
    assert r.status_code == 403
    assert r.json()["detail"] == "Solo socios pueden acceder a esta información"


@pytest.mark.parametrize("metodo,url", SOCIO_PUEDE)
def test_socio_sigue_entrando(cliente, metodo, url):
    r = cliente(_usuario(True)).request(metodo, url)
    assert r.status_code == 200


@pytest.mark.parametrize("metodo,url", SOLO_SOCIOS)
def test_sin_sesion_sigue_siendo_401(cliente, metodo, url):
    r = cliente(None).request(metodo, url, json={"pregunta": "hola"})
    assert r.status_code == 401


def test_las_rutas_declaran_el_control():
    """Si alguien reescribe uno de estos endpoints y pierde el control, falla acá."""
    def dependencias(route):
        pendientes, vistas = list(route.dependant.dependencies), set()
        while pendientes:
            d = pendientes.pop()
            vistas.add(d.call)
            pendientes.extend(d.dependencies)
        return vistas

    rutas = {(m, r.path): r for r in app.routes if isinstance(r, APIRoute) for m in r.methods}
    for metodo, url in SOLO_SOCIOS:
        ruta = rutas[(metodo, url.split("?")[0])]
        assert get_current_socio in dependencias(ruta), url


# ─── Listado y modificaciones: colaboradores solo ingresos y gastos ───────────

from datetime import date
from decimal import Decimal

from app.models.operacion import Operacion
from app.schemas.operacion import DistribucionCreate, IngresoCreate, RetiroCreate
from app.services.operacion_service import crear_distribucion, crear_ingreso, crear_retiro

FECHA = date(2026, 3, 15)


@pytest.fixture
def colaborador_db(db_session):
    """Colaborador real en la base (editar registra quién editó: FK a usuarios)."""
    import uuid
    from app.models import Usuario
    u = Usuario(id=uuid.uuid4(), email="colaborador@test.uy", nombre="Colaborador Test",
                password_hash="$2b$12$test_hash_placeholder", es_socio=False, activo=True)
    db_session.add(u)
    db_session.flush()
    return u


@pytest.fixture
def ops_de_todo_tipo(db_session, usuario_test, areas_test):
    ingreso = crear_ingreso(db_session, IngresoCreate(
        monto_original=Decimal("1000"), moneda_original="UYU", tipo_cambio=Decimal("40.00"),
        fecha=FECHA, localidad="Montevideo", area_id=areas_test["Jurídica"].id,
        cliente="Cliente acceso", descripcion="Ingreso acceso"), usuario_test.id)
    retiro = crear_retiro(db_session, RetiroCreate(
        monto_usd=Decimal("500"), tipo_cambio=Decimal("40.00"), fecha=FECHA,
        localidad="Montevideo", descripcion="Retiro socio"), usuario_test.id)
    distribucion = crear_distribucion(db_session, DistribucionCreate(
        fecha=FECHA, tipo_cambio=Decimal("40.00"), localidad="Montevideo",
        descripcion="Distribución socios", bruno_usd=Decimal("50")), usuario_test.id)
    db_session.flush()
    return {"ingreso": ingreso, "retiro": retiro, "distribucion": distribucion}


def _tipos_listados(client, extra=""):
    r = client.get(f"/api/operaciones/?limit=100&fecha_desde={FECHA}&fecha_hasta={FECHA}{extra}")
    assert r.status_code == 200
    return {op["tipo_operacion"] for op in r.json()}


class TestListadoPorRol:
    def test_colaborador_solo_ve_ingresos_y_gastos(self, cliente, ops_de_todo_tipo):
        assert _tipos_listados(cliente(_usuario(False))) == {"ingreso"}

    def test_colaborador_no_obtiene_retiros_pidiendolos(self, cliente, ops_de_todo_tipo):
        assert _tipos_listados(cliente(_usuario(False)), "&tipo=retiro") == set()

    def test_socio_ve_todo(self, cliente, ops_de_todo_tipo):
        assert _tipos_listados(cliente(_usuario(True))) == {"ingreso", "retiro", "distribucion"}


class TestModificarPorRol:
    @pytest.mark.parametrize("tipo", ["retiro", "distribucion"])
    def test_colaborador_no_anula_movimientos_de_socios(self, cliente, db_session, ops_de_todo_tipo, tipo):
        op = ops_de_todo_tipo[tipo]
        r = cliente(_usuario(False)).patch(f"/api/operaciones/{op.id}/anular")
        assert r.status_code == 403
        assert db_session.get(Operacion, op.id).deleted_at is None

    @pytest.mark.parametrize("tipo", ["retiro", "distribucion"])
    def test_colaborador_no_edita_movimientos_de_socios(self, cliente, db_session, ops_de_todo_tipo, tipo):
        op = ops_de_todo_tipo[tipo]
        r = cliente(_usuario(False)).patch(f"/api/operaciones/{op.id}", json={"descripcion": "cambiado"})
        assert r.status_code == 403
        assert db_session.get(Operacion, op.id).descripcion != "cambiado"

    def test_colaborador_sigue_editando_ingresos(self, cliente, ops_de_todo_tipo, colaborador_db):
        op = ops_de_todo_tipo["ingreso"]
        r = cliente(colaborador_db).patch(f"/api/operaciones/{op.id}", json={"descripcion": "corregido"})
        assert r.status_code == 200
