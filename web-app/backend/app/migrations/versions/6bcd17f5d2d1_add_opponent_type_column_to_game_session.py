"""add opponent_type column to game session

Revision ID: 6bcd17f5d2d1
Revises: b2927ac4706b
Create Date: 2025-03-14 10:41:43.231022

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.enums.opponent_type import OpponentType

# revision identifiers, used by Alembic.
revision = "6bcd17f5d2d1"
down_revision = "b2927ac4706b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sa.Enum(OpponentType, name="opponent_type").create(op.get_bind())  # type: ignore
    op.add_column(
        "game_session",
        sa.Column(
            "opponent_type",
            sa.Enum(OpponentType, name="opponent_type").with_variant(
                postgresql.ENUM(
                    OpponentType,
                    name="opponent_type",
                    create_type=False,
                ),
                "postgresql",
            ),
            nullable=False,
            server_default=OpponentType.ANY.name,
        ),
    )


def downgrade() -> None:
    op.drop_column("game_session", "opponent_type")
    sa.Enum(OpponentType, name="opponent_type").drop(op.get_bind())  # type: ignore
