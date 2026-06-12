"""Add external_reference_url to incident.

Revision ID: 8a2393de33ed
Revises: ff08d822ef2c
Create Date: 2026-06-12 18:40:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "8a2393de33ed"
down_revision = "ff08d822ef2c"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("incident", sa.Column("external_reference_url", sa.String(), nullable=True))


def downgrade():
    op.drop_column("incident", "external_reference_url")
