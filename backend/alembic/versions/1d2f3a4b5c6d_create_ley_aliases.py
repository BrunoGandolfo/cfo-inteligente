"""create_ley_aliases

Revision ID: 1d2f3a4b5c6d
Revises: fb490083a709
Create Date: 2026-04-25 00:00:00.000000

"""

from __future__ import annotations

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "1d2f3a4b5c6d"
down_revision: Union[str, None] = "fb490083a709"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SEED_ALIASES = [
    {"alias": "LUC", "numero": 19889, "anio": 2020},
    {"alias": "LEYDEURGENTECONSIDERACION", "numero": 19889, "anio": 2020},
    {"alias": "LEYDEURGENCIA", "numero": 19889, "anio": 2020},
    {"alias": "LEYANTILAVADO", "numero": 19574, "anio": 2017},
    {"alias": "LEYINTEGRALANTILAVADO", "numero": 19574, "anio": 2017},
    {"alias": "REFORMATRIBUTARIA", "numero": 18083, "anio": 2006},
    {"alias": "LEYIRAE", "numero": 18083, "anio": 2006},
    {"alias": "LEYIRPF", "numero": 18083, "anio": 2006},
    {"alias": "LEYDESOCIEDADESCOMERCIALES", "numero": 16060, "anio": 1989},
    {"alias": "SOCIEDADESCOMERCIALES", "numero": 16060, "anio": 1989},
    {"alias": "LEYDEINCLUSIONFINANCIERA", "numero": 19210, "anio": 2014},
    {"alias": "INCLUSIONFINANCIERA", "numero": 19210, "anio": 2014},
    {"alias": "LEYDEMEDIOS", "numero": 19307, "anio": 2014},
    {"alias": "LEYDECANNABIS", "numero": 19172, "anio": 2013},
    {"alias": "CANNABIS", "numero": 19172, "anio": 2013},
    {"alias": "LEYTRANS", "numero": 19684, "anio": 2018},
    {"alias": "LEYIVE", "numero": 18987, "anio": 2012},
    {"alias": "LEYDEADOPCION", "numero": 18590, "anio": 2009},
    {"alias": "LEYDEVIOLENCIAHACIALASMUJERES", "numero": 19580, "anio": 2017},
    {"alias": "MATRIMONIOIGUALITARIO", "numero": 19075, "anio": 2013},
    {"alias": "UNIONCONCUBINARIA", "numero": 18246, "anio": 2007},
    {"alias": "TELETRABAJO", "numero": 19978, "anio": 2021},
    {"alias": "LEYDEINVERSIONES", "numero": 16906, "anio": 1998},
    {"alias": "LEYDEZONASFRANCAS", "numero": 15921, "anio": 1987},
    {"alias": "LEYFORESTAL", "numero": 15939, "anio": 1987},
    {"alias": "LEYDEDATOSPERSONALES", "numero": 18331, "anio": 2008},
    {"alias": "PROTECCIONDEDATOSPERSONALES", "numero": 18331, "anio": 2008},
    {"alias": "LEYDEACCESOALAINFORMACION", "numero": 18381, "anio": 2008},
    {"alias": "ACCESOALAINFORMACIONPUBLICA", "numero": 18381, "anio": 2008},
    {"alias": "LEYORGANICADELAJUDICATURA", "numero": 15750, "anio": 1985},
    {"alias": "LOT", "numero": 15750, "anio": 1985},
    {"alias": "LEYDEAMPARO", "numero": 16011, "anio": 1988},
    {"alias": "LEYDENEGOCIACIONCOLECTIVA", "numero": 18566, "anio": 2009},
    {"alias": "LIBERTADSINDICAL", "numero": 17940, "anio": 2006},
    {"alias": "LEYDECOOPERATIVAS", "numero": 18407, "anio": 2008},
    {"alias": "LEYDEDEFENSADELCONSUMIDOR", "numero": 17250, "anio": 2000},
    {"alias": "DEFENSADELCONSUMIDOR", "numero": 17250, "anio": 2000},
]


def upgrade() -> None:
    op.create_table(
        "ley_aliases",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("alias", sa.String(length=255), nullable=False),
        sa.Column("norma_id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("now()")),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["norma_id"], ["normas.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("alias", name="uq_ley_aliases_alias"),
    )
    op.create_index("ix_ley_aliases_norma_id", "ley_aliases", ["norma_id"], unique=False)
    op.create_index("ix_ley_aliases_deleted_at", "ley_aliases", ["deleted_at"], unique=False)

    seed_sql = sa.text(
        """
        INSERT INTO ley_aliases (alias, norma_id)
        SELECT :alias, n.id
        FROM normas n
        WHERE n.numero = :numero
          AND n.anio = :anio
          AND upper(n.tipo_norma) LIKE 'LEY%'
        ON CONFLICT (alias) DO NOTHING
        """
    )
    bind = op.get_bind()
    for seed in SEED_ALIASES:
        bind.execute(seed_sql, seed)


def downgrade() -> None:
    op.drop_index("ix_ley_aliases_deleted_at", table_name="ley_aliases")
    op.drop_index("ix_ley_aliases_norma_id", table_name="ley_aliases")
    op.drop_table("ley_aliases")
