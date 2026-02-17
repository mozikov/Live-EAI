"""add the is_studying column to the user table

Revision ID: 60ed4e6954a8
Revises: 27f9a61bd3e9
Create Date: 2024-12-13 12:09:36.762342

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "60ed4e6954a8"
down_revision = "27f9a61bd3e9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("user", sa.Column("is_studying", sa.Boolean(), nullable=True))


def downgrade() -> None:
    op.drop_column("user", "is_studying")
