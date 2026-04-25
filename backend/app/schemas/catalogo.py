"""Schemas Pydantic para catálogos."""

from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AreaResponse(BaseModel):
    """Schema de respuesta para un área del estudio."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nombre: str


class SocioResponse(BaseModel):
    """Schema de respuesta para un socio del estudio."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    nombre: str
    porcentaje_participacion: float
