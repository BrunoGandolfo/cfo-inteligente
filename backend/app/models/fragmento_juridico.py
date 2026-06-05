"""Modelo unificado de fragmentos jurídicos para el motor legal."""
import enum
import uuid

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Column,
    Computed,
    DateTime,
    Enum,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
    text as sa_text,
)
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR, UUID

from app.core.database import Base, utc_now


class FuenteFragmentoJuridico(enum.Enum):
    NORMATIVA = "NORMATIVA"
    JURISPRUDENCIA = "JURISPRUDENCIA"
    DOCTRINA = "DOCTRINA"
    CASO = "CASO"


class FragmentoJuridico(Base):
    __tablename__ = "fragmentos_juridicos"
    __table_args__ = (
        UniqueConstraint("hash_fragmento", name="uq_fragmentos_juridicos_hash_fragmento"),
        Index("ix_fragmentos_juridicos_documento_tsv_gin", "documento_tsv", postgresql_using="gin"),
        Index("ix_fragmentos_juridicos_fuente_documento", "fuente", "documento_origen_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    fuente = Column(
        Enum(FuenteFragmentoJuridico, name="fragmento_juridico_fuente"),
        nullable=False,
    )
    documento_origen_id = Column(UUID(as_uuid=True), nullable=False)
    orden = Column(Integer, nullable=False)
    texto = Column(Text, nullable=False)
    texto_contextualizado = Column(Text, nullable=True)
    embedding = Column(Vector(768), nullable=True)
    documento_tsv = Column(
        TSVECTOR,
        Computed(
            "to_tsvector('spanish', coalesce(texto_contextualizado, texto, ''))",
            persisted=True,
        ),
        nullable=True,
    )
    metadata_cita = Column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=sa_text("'{}'::jsonb"),
    )
    hash_fragmento = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=utc_now,
        nullable=False,
    )
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<FragmentoJuridico fuente={self.fuente.value} orden={self.orden}>"
