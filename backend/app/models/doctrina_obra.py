"""
Modelos para doctrina jurídica general: obras largas y sus fragmentos citables.
"""
import uuid

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import relationship

from app.core.database import Base, utc_now

try:
    from pgvector.sqlalchemy import Vector
    HAS_PGVECTOR = True
except ImportError:
    HAS_PGVECTOR = False


class DoctrinaObra(Base):
    __tablename__ = "doctrina_obras"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    titulo = Column(Text, nullable=False)
    autor = Column(String(500), nullable=True)
    editorial = Column(String(300), nullable=True)
    edicion = Column(String(100), nullable=True)
    anio = Column(SmallInteger, nullable=True)
    isbn = Column(String(20), nullable=True)
    materias = Column(ARRAY(String), nullable=True)
    pdf_path = Column(String(500), nullable=True, unique=True)
    num_paginas = Column(Integer, nullable=True)
    idioma = Column(String(20), nullable=True, default="es")
    clasificado_por_ia = Column(Boolean, nullable=False, default=False)
    confianza_metadata = Column(String(20), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=utc_now,
        nullable=False,
    )
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    fragmentos = relationship("DoctrinaFragmento", back_populates="obra")

    def __repr__(self):
        return f"<DoctrinaObra {self.titulo[:50]}>"


class DoctrinaFragmento(Base):
    __tablename__ = "doctrina_fragmentos"
    __table_args__ = (
        UniqueConstraint("obra_id", "orden", name="uq_doctrina_fragmentos_obra_orden"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    obra_id = Column(
        UUID(as_uuid=True),
        ForeignKey("doctrina_obras.id"),
        nullable=False,
        index=True,
    )
    texto = Column(Text, nullable=False)
    pagina_inicio = Column(Integer, nullable=True)
    pagina_fin = Column(Integer, nullable=True)
    orden = Column(Integer, nullable=False)
    materias = Column(ARRAY(String), nullable=True)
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

    obra = relationship("DoctrinaObra", back_populates="fragmentos")

    def __repr__(self):
        return f"<DoctrinaFragmento obra={self.obra_id} orden={self.orden}>"
