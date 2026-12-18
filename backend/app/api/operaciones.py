from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, or_
from datetime import date, datetime, timezone
from decimal import Decimal
from uuid import UUID
from app.core.database import get_db
from app.core.security import get_current_user, get_current_socio
from app.models.operacion import Operacion, TipoOperacion
from app.models.cliente import Cliente
from app.models.proveedor import Proveedor
from app.models import AccionActividad, Usuario
from app.schemas.operacion import (
    IngresoCreate, GastoCreate, RetiroCreate, DistribucionCreate, OperacionUpdate
)
from app.services import operacion_service
from app.services.actividad_service import nombres_de_quien_cargo, registrar_actividad
from app.services.excel_export_service import generar_excel_operaciones
import uuid
from app.core.access_control import EMAILS_OPERACIONES_CONTABLE, AREA_CONTABLE_ID

router = APIRouter()


def _es_usuario_solo_contable(email: str) -> bool:
    """Verifica si el usuario tiene acceso restringido solo al área Contable."""
    return email.lower() in [e.lower() for e in EMAILS_OPERACIONES_CONTABLE]


# Lo que ve y toca un colaborador (no socio): ingresos y gastos. Retiros y
# distribuciones son movimientos de los socios: solo ellos los ven o modifican.
TIPOS_COLABORADOR = (TipoOperacion.INGRESO, TipoOperacion.GASTO)


def _validar_tipo_para_usuario(usuario: Usuario, operacion: Operacion) -> None:
    """403 si un colaborador intenta tocar un retiro o una distribución."""
    if not usuario.es_socio and operacion.tipo_operacion not in TIPOS_COLABORADOR:
        raise HTTPException(status_code=403, detail="Solo socios pueden ver o modificar retiros y distribuciones")


def _validar_area_contable(email: str, area_id) -> None:
    """Valida que el usuario restringido solo opere en área Contable."""
    if _es_usuario_solo_contable(email) and str(area_id) != AREA_CONTABLE_ID:
        raise HTTPException(status_code=403, detail="Solo puede operar en el área Contable")


@router.get("/")
def get_operaciones(
    db: Session = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
    current_user: Usuario = Depends(get_current_user),
    fecha_desde: date | None = Query(None),
    fecha_hasta: date | None = Query(None),
    localidad: str | None = Query(None),
    tipo: TipoOperacion | None = Query(None),
    buscar: str | None = Query(None, max_length=100),
    offset: int = Query(0, ge=0),
):
    """
    Listar operaciones con todos los campos necesarios.

    Filtros opcionales (los mismos que /api/metricas/operaciones-grafico):
    sin ellos, el comportamiento es el de siempre.
    """
    query = db.query(Operacion)\
        .options(joinedload(Operacion.area))\
        .filter(Operacion.deleted_at.is_(None))

    if fecha_desde:
        query = query.filter(Operacion.fecha >= fecha_desde)
    if fecha_hasta:
        query = query.filter(Operacion.fecha <= fecha_hasta)
    if localidad and localidad != 'Todas':
        query = query.filter(Operacion.localidad == localidad.upper())
    if tipo:
        query = query.filter(Operacion.tipo_operacion == tipo)
    if buscar and buscar.strip():
        # ILIKE con parámetro enlazado; % y _ del usuario se escapan para que
        # busquen el carácter literal y no actúen como comodines.
        texto = buscar.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        patron = "%" + texto + "%"
        query = query.filter(or_(
            Operacion.cliente.ilike(patron, escape="\\"),
            Operacion.proveedor.ilike(patron, escape="\\"),
            Operacion.descripcion.ilike(patron, escape="\\"),
        ))

    # Colaboradores: solo ingresos y gastos (nunca retiros ni distribuciones)
    if not current_user.es_socio:
        query = query.filter(Operacion.tipo_operacion.in_(TIPOS_COLABORADOR))

    # Usuarios con acceso restringido solo ven operaciones del área Contable
    if _es_usuario_solo_contable(current_user.email):
        query = query.filter(Operacion.area_id == AREA_CONTABLE_ID)

    operaciones = query\
        .order_by(desc(Operacion.fecha), desc(Operacion.created_at))\
        .offset(offset)\
        .limit(limit)\
        .all()
    
    cargado_por = nombres_de_quien_cargo(db, [op.id for op in operaciones])

    result = []
    for op in operaciones:
        result.append({
            "id": str(op.id),
            "tipo_operacion": op.tipo_operacion.value if op.tipo_operacion else None,
            "fecha": op.fecha.isoformat() if op.fecha else None,
            "monto_original": float(op.monto_original) if op.monto_original else 0,
            "moneda_original": op.moneda_original.value if op.moneda_original else None,
            "tipo_cambio": float(op.tipo_cambio) if op.tipo_cambio else 0,
            "monto_uyu": float(op.monto_uyu) if op.monto_uyu else 0,
            "monto_usd": float(op.monto_usd) if op.monto_usd else 0,
            # Únicos totales válidos multi-moneda: en retiros y distribuciones
            # monto_uyu y monto_usd son partes distintas del pago, no equivalentes.
            "total_pesificado": float(op.total_pesificado) if op.total_pesificado else 0,
            "total_dolarizado": float(op.total_dolarizado) if op.total_dolarizado else 0,
            "area": {
                "id": str(op.area.id),
                "nombre": op.area.nombre
            } if op.area else None,
            "localidad": op.localidad.value if op.localidad else None,
            "cliente": op.cliente,
            "proveedor": op.proveedor,
            "descripcion": op.descripcion,
            "cargado_por": cargado_por.get(op.id),
        })
    
    return result

@router.get("/export-excel")
def exportar_operaciones_excel(
    fecha_desde: date = Query(...),
    fecha_hasta: date = Query(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_socio)
):
    if fecha_desde > fecha_hasta:
        raise HTTPException(
            status_code=400,
            detail="fecha_desde debe ser menor o igual a fecha_hasta"
        )

    excel_bytes = generar_excel_operaciones(
        db,
        fecha_desde,
        fecha_hasta,
        current_user.nombre
    )

    filename = f"operaciones_{date.today().isoformat()}.xlsx"
    return Response(
        content=excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@router.patch("/{operacion_id}/anular")
def anular_operacion(
    operacion_id: str,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """Anular operación (soft delete)"""
    try:
        op_uuid = uuid.UUID(operacion_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID inválido")
    
    operacion = db.query(Operacion).filter(
        Operacion.id == op_uuid,
        Operacion.deleted_at.is_(None)
    ).first()
    
    if not operacion:
        raise HTTPException(status_code=404, detail="Operación no encontrada")

    _validar_tipo_para_usuario(current_user, operacion)

    # Usuarios restringidos solo pueden anular operaciones de su área
    if _es_usuario_solo_contable(current_user.email) and str(operacion.area_id) != AREA_CONTABLE_ID:
        raise HTTPException(status_code=403, detail="Solo puede modificar operaciones del área Contable")

    operacion.deleted_at = datetime.now(timezone.utc)
    registrar_actividad(db, operacion.id, current_user.id, AccionActividad.ANULAR)
    db.commit()

    return {"message": "Operación anulada"}

@router.post("/ingreso")
def crear_ingreso(data: IngresoCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    _validar_area_contable(current_user.email, data.area_id)
    return operacion_service.crear_ingreso(db, data, current_user.id)

@router.post("/gasto")
def crear_gasto(data: GastoCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    _validar_area_contable(current_user.email, data.area_id)
    return operacion_service.crear_gasto(db, data, current_user.id)

@router.post("/retiro")
def crear_retiro(data: RetiroCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if not current_user.es_socio:
        raise HTTPException(status_code=403, detail="Solo socios pueden registrar retiros")
    return operacion_service.crear_retiro(db, data, current_user.id)

@router.post("/distribucion")
def crear_distribucion(data: DistribucionCreate, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    if not current_user.es_socio:
        raise HTTPException(status_code=403, detail="Solo socios pueden registrar distribuciones")
    return operacion_service.crear_distribucion(db, data, current_user.id)

# ═══════════════════════════════════════════════════════════════
# HELPERS PARA actualizar_operacion (refactorizado para reducir complejidad)
# ═══════════════════════════════════════════════════════════════

def _obtener_operacion_o_404(db: Session, operacion_id: str) -> Operacion:
    """
    Valida UUID y busca operación activa.
    
    Args:
        db: Sesión de base de datos
        operacion_id: ID de operación como string
        
    Returns:
        Operación encontrada
        
    Raises:
        HTTPException 400: ID inválido
        HTTPException 404: Operación no encontrada
    """
    try:
        op_uuid = uuid.UUID(operacion_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="ID inválido")
    
    operacion = db.query(Operacion).filter(
        Operacion.id == op_uuid,
        Operacion.deleted_at.is_(None)
    ).first()
    
    if not operacion:
        raise HTTPException(status_code=404, detail="Operación no encontrada")
    
    return operacion


def _actualizar_campos_basicos(operacion: Operacion, data: dict) -> None:
    """
    Actualiza campos simples de la operación (fecha, descripción, localidad, etc).
    
    Args:
        operacion: Operación a actualizar
        data: Diccionario con campos a actualizar
    """
    from app.models import Localidad
    
    if 'fecha' in data and data['fecha']:
        operacion.fecha = data['fecha']
    
    if 'descripcion' in data:
        operacion.descripcion = data['descripcion']
    
    if 'localidad' in data and data['localidad']:
        operacion.localidad = Localidad[data['localidad'].upper().replace(" ", "_")]
    
    if 'cliente' in data:
        operacion.cliente = data['cliente']
    
    if 'proveedor' in data:
        operacion.proveedor = data['proveedor']
    
    if 'area_id' in data and data['area_id']:
        operacion.area_id = UUID(data['area_id']) if isinstance(data['area_id'], str) else data['area_id']


def _actualizar_montos(operacion: Operacion, data: dict) -> None:
    """
    Actualiza montos y recalcula UYU/USD si es necesario.
    
    Maneja tres casos:
    1. Cambio de monto_original/moneda/tipo_cambio → recalcula ambos
    2. Cambio directo de monto_uyu → recalcula monto_usd
    3. Cambio directo de monto_usd → recalcula monto_uyu
    
    Args:
        operacion: Operación a actualizar
        data: Diccionario con montos a actualizar
    """
    from app.models import Moneda
    from app.services.operacion_service import calcular_montos
    
    recalcular = False
    
    # Actualizar monto original si viene en data
    if 'monto_original' in data and data['monto_original'] is not None:
        operacion.monto_original = Decimal(str(data['monto_original']))
        recalcular = True
    
    if 'moneda_original' in data and data['moneda_original']:
        operacion.moneda_original = Moneda[data['moneda_original']]
        recalcular = True
    
    if 'tipo_cambio' in data and data['tipo_cambio']:
        operacion.tipo_cambio = Decimal(str(data['tipo_cambio']))
        recalcular = True
    
    # Caso especial: montos directos para retiros
    if 'monto_uyu' in data and data['monto_uyu'] is not None:
        operacion.monto_uyu = Decimal(str(data['monto_uyu']))
        if operacion.tipo_cambio and operacion.tipo_cambio > 0:
            operacion.monto_usd = operacion.monto_uyu / operacion.tipo_cambio
    
    if 'monto_usd' in data and data['monto_usd'] is not None:
        operacion.monto_usd = Decimal(str(data['monto_usd']))
        if operacion.tipo_cambio and operacion.tipo_cambio > 0:
            operacion.monto_uyu = operacion.monto_usd * operacion.tipo_cambio
    
    # Recalcular si cambió monto/moneda/TC
    if recalcular and operacion.monto_original and operacion.moneda_original and operacion.tipo_cambio:
        monto_uyu, monto_usd = calcular_montos(
            operacion.monto_original,
            operacion.moneda_original.value,
            operacion.tipo_cambio
        )
        operacion.monto_uyu = monto_uyu
        operacion.monto_usd = monto_usd


@router.patch("/{operacion_id}")
def actualizar_operacion(
    operacion_id: str,
    data: OperacionUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Actualizar operación existente.
    
    Permite actualizar campos básicos (fecha, descripción, localidad, cliente, 
    proveedor, area_id) y montos (monto_original, moneda, tipo_cambio, monto_uyu, monto_usd).
    
    Si se modifican monto_original, moneda_original o tipo_cambio, se recalculan
    automáticamente monto_uyu y monto_usd.
    """
    payload = data.model_dump(exclude_unset=True)
    # 1. Obtener operación (valida UUID y existencia)
    operacion = _obtener_operacion_o_404(db, operacion_id)
    _validar_tipo_para_usuario(current_user, operacion)

    # Usuarios restringidos solo pueden editar operaciones de su área
    if _es_usuario_solo_contable(current_user.email):
        if str(operacion.area_id) != AREA_CONTABLE_ID:
            raise HTTPException(status_code=403, detail="Solo puede modificar operaciones del área Contable")
        # Si intenta cambiar el area_id, validar que sea Contable
        if 'area_id' in payload and payload['area_id'] and str(payload['area_id']) != AREA_CONTABLE_ID:
            raise HTTPException(status_code=403, detail="Solo puede operar en el área Contable")

    # 2. Actualizar campos básicos
    _actualizar_campos_basicos(operacion, payload)
    
    # 3. Actualizar montos (con recálculo si necesario)
    _actualizar_montos(operacion, payload)
    
    # 4. Guardar cambios (y registrar quién editó, en la misma transacción)
    operacion.updated_at = datetime.now(timezone.utc)
    if payload:
        registrar_actividad(db, operacion.id, current_user.id, AccionActividad.EDITAR)
    db.commit()
    db.refresh(operacion)
    
    return {"message": "Operación actualizada correctamente", "id": str(operacion.id)}

@router.get("/clientes/buscar")
def buscar_clientes(q: str = "", db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    clientes = db.query(Cliente).filter(
        Cliente.nombre.ilike(f"%{q}%")
    ).limit(10).all()
    
    return [{"id": str(c.id), "nombre": c.nombre} for c in clientes]

@router.get("/proveedores/buscar")
def buscar_proveedores(q: str = "", db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    proveedores = db.query(Proveedor).filter(
        Proveedor.nombre.ilike(f"%{q}%")
    ).limit(10).all()
    
    return [{"id": str(p.id), "nombre": p.nombre} for p in proveedores]
