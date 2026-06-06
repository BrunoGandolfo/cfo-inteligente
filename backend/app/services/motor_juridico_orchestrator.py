"""Orquestador puro del motor jurídico sobre fragmentos_juridicos."""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any, Literal

from sqlalchemy.orm import Session

from app.services.fragmentos_juridicos_rag_service import buscar_hibrido_fragmentos
from app.services.generacion_fundada_service import (
    GeneracionFundadaError,
    generar_respuesta_fundada,
)
from app.services.verificacion_citas_service import (
    VerificacionCitasResultado,
    verificar_respaldo_citas,
)

logger = logging.getLogger(__name__)

EstadoMotorJuridico = Literal["ok", "ok_sin_verificar", "abstencion"]


@dataclass(frozen=True)
class LatenciasMotorJuridico:
    """Tiempos por capa del pipeline jurídico."""

    busqueda_s: float
    generacion_s: float
    verificacion_s: float
    total_s: float


@dataclass(frozen=True)
class MotorJuridicoResultado:
    """Resultado completo del pipeline jurídico."""

    query: str
    respuesta_cruda: str
    respuesta_renderizada: str
    abstencion: bool
    citas: list[dict[str, Any]]
    citas_invalidas: list[str]
    verificacion: VerificacionCitasResultado
    cantidad_fragmentos: int
    latencias: LatenciasMotorJuridico
    estado: EstadoMotorJuridico


class MotorJuridicoError(RuntimeError):
    """Error del orquestador cuando no existe respuesta jurídica entregable."""

    def __init__(
        self,
        message: str,
        *,
        query: str,
        latencias: LatenciasMotorJuridico,
    ) -> None:
        super().__init__(message)
        self.query = query
        self.latencias = latencias


def consultar_motor_juridico(
    query: str,
    db: Session,
    *,
    fuente: str = "NORMATIVA",
) -> MotorJuridicoResultado:
    """Ejecuta búsqueda, generación fundada y verificación de citas."""
    inicio_total = time.perf_counter()

    inicio_busqueda = time.perf_counter()
    fragmentos = buscar_hibrido_fragmentos(query, db, fuente=fuente)
    busqueda_s = time.perf_counter() - inicio_busqueda
    logger.info(
        "Motor jurídico búsqueda completada: fuente=%s fragmentos=%s latencia=%.3fs",
        fuente,
        len(fragmentos),
        busqueda_s,
    )

    inicio_generacion = time.perf_counter()
    try:
        generacion = generar_respuesta_fundada(query, fragmentos)
    except GeneracionFundadaError as exc:
        generacion_s = time.perf_counter() - inicio_generacion
        total_s = time.perf_counter() - inicio_total
        latencias = LatenciasMotorJuridico(
            busqueda_s=busqueda_s,
            generacion_s=generacion_s,
            verificacion_s=0.0,
            total_s=total_s,
        )
        raise MotorJuridicoError(
            f"Falló la generación fundada del motor jurídico tras {total_s:.3f}s: {exc}",
            query=query,
            latencias=latencias,
        ) from exc

    generacion_s = time.perf_counter() - inicio_generacion
    logger.info("Motor jurídico generación completada: latencia=%.3fs", generacion_s)

    inicio_verificacion = time.perf_counter()
    verificacion = verificar_respaldo_citas(
        generacion.respuesta,
        generacion.fragmentos_usados,
    )
    verificacion_s = time.perf_counter() - inicio_verificacion
    total_s = time.perf_counter() - inicio_total

    if generacion.abstencion:
        estado: EstadoMotorJuridico = "abstencion"
    elif verificacion.estado == "no_verificado":
        estado = "ok_sin_verificar"
    else:
        estado = "ok"

    if estado == "ok_sin_verificar":
        logger.warning("Motor jurídico respondió sin verificación completa: errores=%s", verificacion.errores)
    if generacion.citas_invalidas:
        logger.warning("Motor jurídico detectó citas inválidas: %s", generacion.citas_invalidas)
    if verificacion.no_respaldadas:
        logger.warning(
            "Motor jurídico detectó oraciones no respaldadas: %s",
            [item.oracion for item in verificacion.no_respaldadas],
        )

    logger.info(
        "Motor jurídico completado: estado=%s total=%.3fs busqueda=%.3fs generacion=%.3fs verificacion=%.3fs",
        estado,
        total_s,
        busqueda_s,
        generacion_s,
        verificacion_s,
    )

    return MotorJuridicoResultado(
        query=query,
        respuesta_cruda=generacion.respuesta,
        respuesta_renderizada=generacion.respuesta_renderizada,
        abstencion=generacion.abstencion,
        citas=generacion.citas,
        citas_invalidas=generacion.citas_invalidas,
        verificacion=verificacion,
        cantidad_fragmentos=len(fragmentos),
        latencias=LatenciasMotorJuridico(
            busqueda_s=busqueda_s,
            generacion_s=generacion_s,
            verificacion_s=verificacion_s,
            total_s=total_s,
        ),
        estado=estado,
    )
