"""Update Sentence model

Revision ID: 060299fcb26e
Revises: 
Create Date: 2024-06-13 16:09:58.595723

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '060299fcb26e'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Antes la tabla la creaba app.py, así que en las bases existentes ya está
    if sa.inspect(op.get_bind()).has_table('sentences'):
        return
    op.create_table(
        'sentences',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('url', sa.String(), nullable=False),
        sa.Column('pdf_url', sa.String()),
        sa.Column('sentence_title', sa.String()),
        sa.Column('full_text', sa.Text()),
        sa.Column('summary_text', sa.Text()),
        sa.Column('date_created', sa.DateTime()),
    )
    op.create_index('ix_sentences_url', 'sentences', ['url'], unique=True)
    op.create_index('ix_sentences_pdf_url', 'sentences', ['pdf_url'], unique=True)


def downgrade() -> None:
    op.drop_table('sentences')
