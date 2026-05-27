"""
Suite de tests para el módulo Jurisprudencia (sentencias BJN) - CFO Inteligente.

Cubre: api/jurisprudencia.py, services/jurisprudencia_service.py,
models/sentencia.py.

Estructura inspirada en tests/test_contable.py:
- Sección 1: RBAC (401/403/200 según rol y whitelist)
- Sección 2: GET /buscar (full-text + ILIKE + paginación + estructura)
- Sección 3: GET / (listar con filtros materia/sede/fecha + paginación + orden)
- Sección 4: GET /{id} (200, 404, soft-deleted no aparece)
- Sección 5: GET /bjn/{bjn_id} (200, 404, soft-deleted no aparece)
- Sección 6: DELETE /{id} (solo socio, soft delete, 403 no-socio, 404)
- Sección 7: Soft delete excluye de búsqueda y listado

Ejecutar:
    cd backend
    pytest tests/test_jurisprudencia.py -v
"""

import uuid
from datetime import date, datetime, timedelta, timezone
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from app.core.database import get_db
from app.core.security import get_current_user
from app.main import app
from app.models.sentencia import Sentencia
from app.services import jurisprudencia_service


# =============================================================================
# Fixtures de usuarios mockeados
# =============================================================================


@pytest.fixture
def mock_usuario_socio():
    """Socio (es_socio=True). Bypassa la whitelist."""
    usuario = Mock()
    usuario.id = uuid.uuid4()
    usuario.email = "socio.fuera.whitelist@grupoconexion.uy"
    usuario.nombre = "Socio Test"
    usuario.es_socio = True
    usuario.activo = True
    return usuario


@pytest.fixture
def mock_usuario_colaborador_autorizado():
    """Colaborador (no socio) presente en USUARIOS_ACCESO_JURISPRUDENCIA."""
    usuario = Mock()
    usuario.id = uuid.uuid4()
    usuario.email = "gferrari@grupoconexion.uy"
    usuario.nombre = "Gabriela Ferrari"
    usuario.es_socio = False
    usuario.activo = True
    return usuario


@pytest.fixture
def mock_usuario_colaborador_no_autorizado():
    """Colaborador (no socio) que NO está en la whitelist de jurisprudencia."""
    usuario = Mock()
    usuario.id = uuid.uuid4()
    usuario.email = "intruso@grupoconexion.uy"
    usuario.nombre = "Intruso"
    usuario.es_socio = False
    usuario.activo = True
    return usuario


# =============================================================================
# Fixtures de TestClient
# =============================================================================


def _build_client(usuario):
    mock_db = Mock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: usuario
    client = TestClient(app)
    return client, mock_db, usuario


@pytest.fixture
def client_socio(mock_usuario_socio):
    client, mock_db, usuario = _build_client(mock_usuario_socio)
    yield client, mock_db, usuario
    app.dependency_overrides.clear()


@pytest.fixture
def client_colaborador_ok(mock_usuario_colaborador_autorizado):
    client, mock_db, usuario = _build_client(mock_usuario_colaborador_autorizado)
    yield client, mock_db, usuario
    app.dependency_overrides.clear()


@pytest.fixture
def client_colaborador_denegado(mock_usuario_colaborador_no_autorizado):
    client, mock_db, usuario = _build_client(mock_usuario_colaborador_no_autorizado)
    yield client, mock_db, usuario
    app.dependency_overrides.clear()


@pytest.fixture
def client_sin_auth():
    app.dependency_overrides.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def client_con_db(db_session):
    """Cliente que usa la sesión real de BD para tests de integración."""

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    def _build(usuario):
        app.dependency_overrides[get_current_user] = lambda: usuario
        return TestClient(app)

    yield _build, db_session
    app.dependency_overrides.clear()


# =============================================================================
# Helpers
# =============================================================================


def _crear_usuario_en_bd(db_session, *, es_socio: bool = True, email: str | None = None):
    """Crea un usuario real en la BD para FKs y dependencias."""
    from app.models.usuario import Usuario

    if email is None:
        email = f"u-{uuid.uuid4().hex[:8]}@test.local"
    usuario = Usuario(
        id=uuid.uuid4(),
        email=email,
        nombre="Test User",
        password_hash="$2b$12$placeholder",
        es_socio=es_socio,
        activo=True,
    )
    db_session.add(usuario)
    db_session.flush()
    return usuario


def _crear_sentencia(db_session, **overrides) -> Sentencia:
    """Crea una Sentencia persistida en la sesión de test."""
    defaults = dict(
        bjn_id=f"BJN-{uuid.uuid4().hex[:10]}",
        numero=f"S-{uuid.uuid4().hex[:6]}",
        sede="Juzgado Letrado de Primera Instancia en lo Civil de 1° Turno",
        fecha=date(2024, 3, 15),
        tipo="Sentencia Definitiva",
        importancia="ALTA",
        materias=["civil", "contratos"],
        firmantes=["Dr. Juan Pérez"],
        abstract="Resolución sobre incumplimiento contractual.",
        descriptores=["incumplimiento", "daños y perjuicios"],
        texto_completo=(
            "VISTOS: estos autos caratulados sobre incumplimiento contractual. "
            "RESULTANDO que la parte actora promovió demanda reclamando daños y "
            "perjuicios derivados del incumplimiento del contrato de arrendamiento."
        ),
        resumen_ia=None,
        resumen_generado_at=None,
        query_origen="incumplimiento contractual",
    )
    defaults.update(overrides)
    sentencia = Sentencia(**defaults)
    db_session.add(sentencia)
    db_session.flush()
    return sentencia


# =============================================================================
# SECCIÓN 1: RBAC
# =============================================================================


class TestRBAC:
    """Permisos en todos los endpoints según whitelist y es_socio."""

    def test_buscar_sin_auth_es_401(self, client_sin_auth):
        response = client_sin_auth.get("/api/jurisprudencia/buscar?q=civil")
        assert response.status_code == 401

    def test_listar_sin_auth_es_401(self, client_sin_auth):
        response = client_sin_auth.get("/api/jurisprudencia/")
        assert response.status_code == 401

    def test_obtener_sin_auth_es_401(self, client_sin_auth):
        response = client_sin_auth.get(f"/api/jurisprudencia/{uuid.uuid4()}")
        assert response.status_code == 401

    def test_obtener_por_bjn_sin_auth_es_401(self, client_sin_auth):
        response = client_sin_auth.get("/api/jurisprudencia/bjn/BJN-123")
        assert response.status_code == 401

    def test_eliminar_sin_auth_es_401(self, client_sin_auth):
        response = client_sin_auth.delete(f"/api/jurisprudencia/{uuid.uuid4()}")
        assert response.status_code == 401

    def test_buscar_colaborador_no_autorizado_es_403(self, client_colaborador_denegado):
        client, _, _ = client_colaborador_denegado
        response = client.get("/api/jurisprudencia/buscar?q=civil")
        assert response.status_code == 403

    def test_listar_colaborador_no_autorizado_es_403(self, client_colaborador_denegado):
        client, _, _ = client_colaborador_denegado
        response = client.get("/api/jurisprudencia/")
        assert response.status_code == 403

    def test_obtener_colaborador_no_autorizado_es_403(self, client_colaborador_denegado):
        client, _, _ = client_colaborador_denegado
        response = client.get(f"/api/jurisprudencia/{uuid.uuid4()}")
        assert response.status_code == 403

    def test_eliminar_colaborador_no_autorizado_es_403(self, client_colaborador_denegado):
        client, _, _ = client_colaborador_denegado
        response = client.delete(f"/api/jurisprudencia/{uuid.uuid4()}")
        assert response.status_code == 403

    def test_buscar_colaborador_autorizado_es_200(self, client_con_db):
        """Colaborador whitelisted accede correctamente."""
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=False, email="gferrari@grupoconexion.uy")
        client = build_client(u)
        response = client.get("/api/jurisprudencia/buscar?q=test")
        assert response.status_code == 200

    def test_socio_fuera_de_whitelist_tiene_acceso(self, client_con_db):
        """es_socio=True bypassa USUARIOS_ACCESO_JURISPRUDENCIA."""
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(
            db, es_socio=True, email="otro.socio@cualquiercosa.com"
        )
        client = build_client(u)
        response = client.get("/api/jurisprudencia/")
        assert response.status_code == 200


# =============================================================================
# SECCIÓN 2: GET /buscar
# =============================================================================


class TestBuscarEndpoint:
    """GET /api/jurisprudencia/buscar"""

    def test_query_vacio_devuelve_total_cero(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        # Crear sentencias para confirmar que el filtro vacío no las trae
        _crear_sentencia(db)
        _crear_sentencia(db)

        client = build_client(u)
        # Query con sólo espacios → service detecta vacío
        response = client.get("/api/jurisprudencia/buscar?q=%20%20%20")
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 0
        assert body["sentencias"] == []

    def test_query_sin_parametro_es_422(self, client_socio):
        client, _, _ = client_socio
        response = client.get("/api/jurisprudencia/buscar")
        assert response.status_code == 422

    def test_estructura_respuesta_busqueda(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(
            db,
            numero="123/2024",
            sede="Tribunal Apelaciones Civil 1°",
            materias=["civil", "arrendamientos"],
            texto_completo="Texto sobre arrendamiento urbano y desalojo.",
        )

        client = build_client(u)
        response = client.get("/api/jurisprudencia/buscar?q=arrendamiento")
        assert response.status_code == 200
        body = response.json()
        assert set(body.keys()) == {"total", "sentencias", "query", "limit", "offset"}
        assert body["query"] == "arrendamiento"
        assert body["total"] >= 1
        item = body["sentencias"][0]
        # SentenciaResumen
        for campo in ("id", "numero", "sede", "fecha", "materias", "tiene_resumen_ia", "created_at"):
            assert campo in item
        # texto_completo NO debe estar en el resumen
        assert "texto_completo" not in item

    def test_busqueda_real_full_text(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(
            db,
            numero="A-1",
            texto_completo="Sentencia sobre divorcio y régimen de visitas.",
            materias=["familia"],
        )
        _crear_sentencia(
            db,
            numero="A-2",
            texto_completo="Cobranza ejecutiva de pesos uruguayos.",
            materias=["civil"],
        )

        client = build_client(u)
        response = client.get("/api/jurisprudencia/buscar?q=divorcio")
        assert response.status_code == 200
        body = response.json()
        assert body["total"] >= 1
        numeros = {s["numero"] for s in body["sentencias"]}
        assert "A-1" in numeros
        assert "A-2" not in numeros

    def test_busqueda_paginacion(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        # Crear varias sentencias que matcheen ILIKE por sede
        for i in range(5):
            _crear_sentencia(
                db,
                numero=f"P-{i}",
                sede=f"Juzgado UNIQUEPAGTOKEN tercero {i}",
                texto_completo="contenido genérico",
            )

        client = build_client(u)
        r1 = client.get("/api/jurisprudencia/buscar?q=UNIQUEPAGTOKEN&limit=2&offset=0")
        r2 = client.get("/api/jurisprudencia/buscar?q=UNIQUEPAGTOKEN&limit=2&offset=2")
        assert r1.status_code == 200 and r2.status_code == 200
        b1, b2 = r1.json(), r2.json()
        assert b1["total"] == 5
        assert b2["total"] == 5
        assert len(b1["sentencias"]) == 2
        assert len(b2["sentencias"]) == 2
        ids1 = {s["id"] for s in b1["sentencias"]}
        ids2 = {s["id"] for s in b2["sentencias"]}
        assert ids1.isdisjoint(ids2)

    def test_buscar_limit_invalido_es_422(self, client_socio):
        client, _, _ = client_socio
        response = client.get("/api/jurisprudencia/buscar?q=test&limit=999")
        assert response.status_code == 422

    def test_tiene_resumen_ia_true(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(
            db,
            numero="R-1",
            texto_completo="Conflicto laboral despido especial-token",
            resumen_ia="Resumen generado por IA",
            resumen_generado_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )

        client = build_client(u)
        response = client.get("/api/jurisprudencia/buscar?q=especial-token")
        body = response.json()
        assert body["total"] >= 1
        item = next(s for s in body["sentencias"] if s["numero"] == "R-1")
        assert item["tiene_resumen_ia"] is True


# =============================================================================
# SECCIÓN 3: GET / (listar)
# =============================================================================


class TestListarEndpoint:
    """GET /api/jurisprudencia/ con filtros y paginación."""

    def test_listar_estructura_y_paginacion(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        for _ in range(4):
            _crear_sentencia(db)

        client = build_client(u)
        r1 = client.get("/api/jurisprudencia/?limit=2&offset=0")
        r2 = client.get("/api/jurisprudencia/?limit=2&offset=2")
        assert r1.status_code == 200 and r2.status_code == 200
        b1 = r1.json()
        assert set(b1.keys()) == {"total", "sentencias", "limit", "offset"}
        assert b1["total"] == 4
        assert len(b1["sentencias"]) == 2
        assert len(r2.json()["sentencias"]) == 2

    def test_listar_filtra_por_materia(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(db, numero="M-1", materias=["civil", "contratos"])
        _crear_sentencia(db, numero="M-2", materias=["penal"])
        _crear_sentencia(db, numero="M-3", materias=["laboral"])

        client = build_client(u)
        response = client.get("/api/jurisprudencia/?materia=penal")
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 1
        assert body["sentencias"][0]["numero"] == "M-2"

    def test_listar_filtra_por_sede(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(db, numero="S-1", sede="Tribunal Apelaciones Civil 2°")
        _crear_sentencia(db, numero="S-2", sede="Juzgado Letrado de Familia")

        client = build_client(u)
        response = client.get("/api/jurisprudencia/?sede=Familia")
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 1
        assert body["sentencias"][0]["numero"] == "S-2"

    def test_listar_filtra_por_rango_fechas(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(db, numero="F-1", fecha=date(2023, 1, 15))
        _crear_sentencia(db, numero="F-2", fecha=date(2024, 6, 10))
        _crear_sentencia(db, numero="F-3", fecha=date(2025, 2, 1))

        client = build_client(u)
        response = client.get(
            "/api/jurisprudencia/?fecha_desde=2024-01-01&fecha_hasta=2024-12-31"
        )
        assert response.status_code == 200
        body = response.json()
        assert body["total"] == 1
        assert body["sentencias"][0]["numero"] == "F-2"

    def test_listar_orden_fecha_desc_nulls_last(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(db, numero="O-1", fecha=date(2023, 1, 1))
        _crear_sentencia(db, numero="O-2", fecha=date(2025, 1, 1))
        _crear_sentencia(db, numero="O-3", fecha=date(2024, 1, 1))
        _crear_sentencia(db, numero="O-4", fecha=None)

        client = build_client(u)
        response = client.get("/api/jurisprudencia/?limit=10")
        body = response.json()
        assert body["total"] == 4
        numeros = [s["numero"] for s in body["sentencias"]]
        # O-2 (2025) > O-3 (2024) > O-1 (2023) > O-4 (None) al final
        assert numeros.index("O-2") < numeros.index("O-3") < numeros.index("O-1")
        assert numeros[-1] == "O-4"

    def test_listar_limit_invalido_es_422(self, client_socio):
        client, _, _ = client_socio
        response = client.get("/api/jurisprudencia/?limit=999")
        assert response.status_code == 422


# =============================================================================
# SECCIÓN 4: GET /{sentencia_id}
# =============================================================================


class TestObtenerPorId:
    """GET /api/jurisprudencia/{id}"""

    def test_obtener_existente_estructura_completa(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        s = _crear_sentencia(
            db,
            numero="OK-1",
            texto_completo="Texto enorme con muchos párrafos.",
            resumen_ia="Resumen IA",
            resumen_generado_at=datetime.now(timezone.utc).replace(tzinfo=None),
        )

        client = build_client(u)
        response = client.get(f"/api/jurisprudencia/{s.id}")
        assert response.status_code == 200
        body = response.json()
        # SentenciaCompleta
        assert body["id"] == str(s.id)
        assert body["numero"] == "OK-1"
        assert body["texto_completo"] == "Texto enorme con muchos párrafos."
        assert body["resumen_ia"] == "Resumen IA"
        assert body["resumen_generado_at"] is not None
        assert "created_at" in body
        assert "updated_at" in body

    def test_obtener_inexistente_es_404(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        client = build_client(u)
        response = client.get(f"/api/jurisprudencia/{uuid.uuid4()}")
        assert response.status_code == 404
        assert response.json()["detail"] == "Sentencia no encontrada"

    def test_obtener_uuid_malformado_es_422(self, client_socio):
        client, _, _ = client_socio
        response = client.get("/api/jurisprudencia/no-es-un-uuid")
        assert response.status_code == 422

    def test_obtener_soft_deleted_es_404(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        s = _crear_sentencia(db)
        s.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.flush()

        client = build_client(u)
        response = client.get(f"/api/jurisprudencia/{s.id}")
        assert response.status_code == 404


# =============================================================================
# SECCIÓN 5: GET /bjn/{bjn_id}
# =============================================================================


class TestObtenerPorBjnId:
    """GET /api/jurisprudencia/bjn/{bjn_id}"""

    def test_obtener_por_bjn_existente(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        s = _crear_sentencia(db, bjn_id="BJN-UNICO-999")

        client = build_client(u)
        response = client.get("/api/jurisprudencia/bjn/BJN-UNICO-999")
        assert response.status_code == 200
        body = response.json()
        assert body["id"] == str(s.id)
        assert body["bjn_id"] == "BJN-UNICO-999"
        # SentenciaCompleta incluye texto_completo
        assert "texto_completo" in body

    def test_obtener_por_bjn_inexistente_es_404(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        client = build_client(u)
        response = client.get("/api/jurisprudencia/bjn/BJN-NO-EXISTE-XYZ")
        assert response.status_code == 404

    def test_bjn_soft_deleted_es_404(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        s = _crear_sentencia(db, bjn_id="BJN-BORRADA")
        s.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.flush()

        client = build_client(u)
        response = client.get("/api/jurisprudencia/bjn/BJN-BORRADA")
        assert response.status_code == 404


# =============================================================================
# SECCIÓN 6: DELETE /{sentencia_id}
# =============================================================================


class TestEliminarEndpoint:
    """DELETE /api/jurisprudencia/{id}"""

    def test_socio_puede_eliminar_y_marca_soft_delete(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        s = _crear_sentencia(db)
        sid = s.id

        client = build_client(u)
        response = client.delete(f"/api/jurisprudencia/{sid}")
        assert response.status_code == 200
        body = response.json()
        assert body["mensaje"] == "Sentencia eliminada"
        assert body["id"] == str(sid)

        # Verificar soft delete (NO borrado físico)
        db.expire_all()
        leida = db.query(Sentencia).filter(Sentencia.id == sid).first()
        assert leida is not None
        assert leida.deleted_at is not None

    def test_colaborador_autorizado_no_puede_eliminar_es_403(self, client_con_db):
        """Whitelisted pero no socio: pasa _verificar_acceso pero falla por no-socio."""
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(
            db, es_socio=False, email="gferrari@grupoconexion.uy"
        )
        s = _crear_sentencia(db)

        client = build_client(u)
        response = client.delete(f"/api/jurisprudencia/{s.id}")
        assert response.status_code == 403
        assert "Solo socios" in response.json()["detail"]

        # No fue marcada como eliminada
        db.expire_all()
        leida = db.query(Sentencia).filter(Sentencia.id == s.id).first()
        assert leida.deleted_at is None

    def test_eliminar_inexistente_es_404(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        client = build_client(u)
        response = client.delete(f"/api/jurisprudencia/{uuid.uuid4()}")
        assert response.status_code == 404

    def test_eliminar_ya_eliminada_es_404(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        s = _crear_sentencia(db)
        s.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.flush()

        client = build_client(u)
        response = client.delete(f"/api/jurisprudencia/{s.id}")
        assert response.status_code == 404


# =============================================================================
# SECCIÓN 7: Soft delete invisible en búsqueda / listado
# =============================================================================


class TestSoftDeleteInvisible:
    """Sentencias con deleted_at no deben aparecer en /buscar ni en /."""

    def test_soft_deleted_no_aparece_en_listado(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        viva = _crear_sentencia(db, numero="VIVA")
        muerta = _crear_sentencia(db, numero="MUERTA")
        muerta.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.flush()

        client = build_client(u)
        response = client.get("/api/jurisprudencia/")
        assert response.status_code == 200
        body = response.json()
        numeros = {s["numero"] for s in body["sentencias"]}
        assert "VIVA" in numeros
        assert "MUERTA" not in numeros
        assert body["total"] == 1
        # Verificar también que la viva sigue accesible
        assert viva.id is not None

    def test_soft_deleted_no_aparece_en_busqueda(self, client_con_db):
        build_client, db = client_con_db
        u = _crear_usuario_en_bd(db, es_socio=True)
        _crear_sentencia(
            db,
            numero="VIVA-BUSQ",
            texto_completo="palabra_unica_busqueda contenido vivo",
        )
        muerta = _crear_sentencia(
            db,
            numero="MUERTA-BUSQ",
            texto_completo="palabra_unica_busqueda contenido muerto",
        )
        muerta.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.flush()

        client = build_client(u)
        response = client.get("/api/jurisprudencia/buscar?q=palabra_unica_busqueda")
        assert response.status_code == 200
        body = response.json()
        numeros = {s["numero"] for s in body["sentencias"]}
        assert "VIVA-BUSQ" in numeros
        assert "MUERTA-BUSQ" not in numeros


# =============================================================================
# SECCIÓN 8: Service helpers (cobertura adicional)
# =============================================================================


class TestServiceHelpers:
    """Tests directos contra jurisprudencia_service."""

    def test_buscar_sentencias_query_none(self, db_session):
        res = jurisprudencia_service.buscar_sentencias(db_session, None)  # type: ignore[arg-type]
        assert res == {
            "total": 0,
            "sentencias": [],
            "query": None,
            "limit": 20,
            "offset": 0,
        }

    def test_buscar_sentencias_query_solo_espacios(self, db_session):
        res = jurisprudencia_service.buscar_sentencias(db_session, "   ")
        assert res["total"] == 0
        assert res["sentencias"] == []

    def test_obtener_sentencia_inexistente_devuelve_none(self, db_session):
        assert jurisprudencia_service.obtener_sentencia(db_session, uuid.uuid4()) is None

    def test_obtener_por_bjn_id_inexistente_devuelve_none(self, db_session):
        assert jurisprudencia_service.obtener_por_bjn_id(db_session, "INEXISTENTE-XYZ") is None

    def test_eliminar_sentencia_inexistente_devuelve_false(self, db_session):
        assert jurisprudencia_service.eliminar_sentencia(db_session, uuid.uuid4()) is False

    def test_eliminar_sentencia_existente_devuelve_true(self, db_session):
        s = _crear_sentencia(db_session)
        assert jurisprudencia_service.eliminar_sentencia(db_session, s.id) is True

    def test_listar_sin_filtros(self, db_session):
        for _ in range(3):
            _crear_sentencia(db_session)
        res = jurisprudencia_service.listar_sentencias(db_session)
        assert res["total"] == 3
        assert len(res["sentencias"]) == 3
        assert res["limit"] == 20
        assert res["offset"] == 0
