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
