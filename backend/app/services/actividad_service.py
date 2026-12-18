"""Registro de actividad sobre operaciones (quién crea, edita o anula)."""

from collections.abc import Iterable
from uuid import UUID

from sqlalchemy.orm import Session

from app.models import AccionActividad, OperacionActividad, Usuario


def registrar_actividad(
    db: Session,
    operacion_id: UUID,
    usuario_id: UUID,
    accion: AccionActividad,
) -> OperacionActividad:
    """
    Agrega una entrada al registro de actividad SIN hacer commit.

    El llamador es dueño de la transacción: la entrada se confirma junto con
    el cambio de la operación, o se descarta con él. Así nunca queda una
    operación sin su registro ni un registro sin su operación.
    """
    actividad = OperacionActividad(
        operacion_id=operacion_id,
        usuario_id=usuario_id,
        accion=accion.value,
    )
    db.add(actividad)
    return actividad


def nombres_de_quien_cargo(db: Session, operacion_ids: Iterable[UUID]) -> dict[UUID, str]:
    """
    Devuelve {operacion_id: nombre del usuario que la creó} en UNA consulta.

    Solo lectura. Las operaciones cargadas antes de existir el registro de
    actividad (octubre 2026) no tienen fila y quedan fuera del diccionario.
    """
    ids = list(operacion_ids)
    if not ids:
        return {}
    filas = (
        db.query(OperacionActividad.operacion_id, Usuario.nombre)
        .join(Usuario, Usuario.id == OperacionActividad.usuario_id)
        .filter(
            OperacionActividad.operacion_id.in_(ids),
            OperacionActividad.accion == AccionActividad.CREAR.value,
        )
        .all()
    )
    return {operacion_id: nombre for operacion_id, nombre in filas}
