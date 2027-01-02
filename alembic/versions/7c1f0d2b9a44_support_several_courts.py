"""Support several courts

Revision ID: 7c1f0d2b9a44
Revises: 060299fcb26e
Create Date: 2027-01-02

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '7c1f0d2b9a44'
down_revision: Union[str, None] = '060299fcb26e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('sentences', sa.Column('source', sa.String()))
    op.add_column('sentences', sa.Column('external_id', sa.String()))
    op.add_column('sentences', sa.Column('court', sa.String()))
    op.add_column('sentences', sa.Column('jurisdiction', sa.String()))
    op.add_column('sentences', sa.Column('decision_date', sa.Date()))

    # Hasta acá todos los fallos son de la CSJN y su id es el del sitio de la Corte
    op.execute("""
        UPDATE sentences
        SET source = 'csjn',
            external_id = id::text,
            court = 'Corte Suprema de Justicia de la Nación',
            jurisdiction = 'Federal'
    """)

    for column in ('source', 'external_id', 'court', 'jurisdiction'):
        op.alter_column('sentences', column, nullable=False)
    op.create_unique_constraint('uq_sentences_source_external_id', 'sentences', ['source', 'external_id'])

    # El id pasa a ser autoincremental: la secuencia sigue después del mayor id ya usado
    op.execute("""
        SELECT setval(pg_get_serial_sequence('sentences', 'id'), COALESCE(MAX(id), 0) + 1, false)
        FROM sentences
    """)


def downgrade() -> None:
    others = op.get_bind().execute(sa.text("SELECT COUNT(*) FROM sentences WHERE source <> 'csjn'")).scalar()
    if others:
        raise RuntimeError(f'Hay {others} fallos de otros tribunales que el esquema anterior no puede guardar')

    op.drop_constraint('sentences_pkey', 'sentences', type_='primary')
    op.execute('UPDATE sentences SET id = external_id::integer')
    op.create_primary_key('sentences_pkey', 'sentences', ['id'])
    op.drop_constraint('uq_sentences_source_external_id', 'sentences', type_='unique')
    for column in ('decision_date', 'jurisdiction', 'court', 'external_id', 'source'):
        op.drop_column('sentences', column)
