"""add is_agreed field to user table

Revision ID: 27f9a61bd3e9
Revises: 0e9f94974022
Create Date: 2024-12-05 12:10:29.916575

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "27f9a61bd3e9"
down_revision = "0e9f94974022"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "user",
        sa.Column(
            "is_agreed", sa.Boolean(), nullable=False, server_default=sa.sql.false()
        ),
    )


def downgrade() -> None:
    op.drop_column("user", "is_agreed")
