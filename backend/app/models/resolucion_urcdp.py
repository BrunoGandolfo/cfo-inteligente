"""
Modelo ResolucionURCDP — resoluciones, dictamenes e informes de la URCDP.

URCDP: Unidad Reguladora y de Control de Datos Personales (Uruguay).
"""
import uuid

from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import UUID

from app.core.database import Base, utc_now

try:
    from pgvector.sqlalchemy import Vector
    HAS_PGVECTOR = True
except ImportError:
    HAS_PGVECTOR = False


class ResolucionURCDP(Base):
    __tablename__ = "resoluciones_urcdp"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    numero = Column(String(50), nullable=True)
    anio = Column(Integer, nullable=True)
    fecha = Column(Date, nullable=True)
    tipo = Column(String(20), nullable=False)
    subtipo = Column(String(50), nullable=True)
    organismo_denunciado = Column(String(300), nullable=True)
    tema = Column(String(200), nullable=True)
    resultado = Column(String(100), nullable=True)
    texto_completo = Column(Text, nullable=False)
    fuente_url = Column(String(500), nullable=True)
    archivo_origen = Column(String(200), nullable=False)
    tema_detalle = Column(String(300), nullable=True)
    resultado_detalle = Column(String(300), nullable=True)
    normas_citadas = Column(Text, nullable=True)
    clasificado_por_ia = Column(Boolean, nullable=True, default=False)
    clasificado_at = Column(DateTime(timezone=False), nullable=True)
    rescrapeado = Column(Boolean, nullable=True, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=utc_now,
        nullable=False,
    )
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    if HAS_PGVECTOR:
        embedding = Column(Vector(768), nullable=True)

    def __repr__(self):
        return f"<ResolucionURCDP {self.tipo} {self.numero or self.archivo_origen}>"
