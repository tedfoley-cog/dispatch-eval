"""Adds external_reference_url to incident.

Revision ID: 5c9d12342159
Revises: ff08d822ef2c
Create Date: 2026-06-12 17:23:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "5c9d12342159"
down_revision = "ff08d822ef2c"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("incident", sa.Column("external_reference_url", sa.String(), nullable=True))


def downgrade():
    op.drop_column("incident", "external_reference_url")
