"""agregar columnas clasificacion urcdp

Revision ID: a1b2c3d4e5f7
Revises: 07eb838af6dd
Create Date: 2026-04-30
"""
from alembic import op
import sqlalchemy as sa

revision = 'a1b2c3d4e5f7'
down_revision = '07eb838af6dd'
branch_labels = None
depends_on = None

def upgrade():
    conn = op.get_bind()
    # Solo agregar si no existen
    for col, tipo in [
        ('tema_detalle', 'VARCHAR(300)'),
        ('resultado_detalle', 'VARCHAR(300)'),
        ('normas_citadas', 'TEXT'),
        ('clasificado_por_ia', 'BOOLEAN DEFAULT FALSE'),
        ('clasificado_at', 'TIMESTAMP'),
        ('rescrapeado', 'BOOLEAN DEFAULT FALSE'),
    ]:
        result = conn.execute(sa.text(
            "SELECT count(*) FROM information_schema.columns "
            "WHERE table_name='resoluciones_urcdp' AND column_name=:col"
        ), {"col": col})
        if result.scalar() == 0:
            op.add_column('resoluciones_urcdp', sa.Column(col, sa.Text() if tipo == 'TEXT' else sa.String(300) if 'VARCHAR' in tipo else sa.Boolean() if 'BOOLEAN' in tipo else sa.DateTime()))

def downgrade():
    for col in ['tema_detalle', 'resultado_detalle', 'normas_citadas', 'clasificado_por_ia', 'clasificado_at', 'rescrapeado']:
        op.drop_column('resoluciones_urcdp', col)
