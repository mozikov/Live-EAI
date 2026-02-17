"""add the studyplace column to the user table

Revision ID: a6ac6c845f99
Revises: 60ed4e6954a8
Create Date: 2024-12-13 12:39:55.958330

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "a6ac6c845f99"
down_revision = "60ed4e6954a8"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("user", sa.Column("studyplace", sa.String(length=255), nullable=True))


def downgrade() -> None:
    op.drop_column("user", "studyplace")
