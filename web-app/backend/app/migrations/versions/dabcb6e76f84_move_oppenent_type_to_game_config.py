"""move oppenent type to game config

Revision ID: dabcb6e76f84
Revises: 49e3cd329e26
Create Date: 2025-04-04 10:01:57.090296

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.enums.opponent_type import OpponentType

# revision identifiers, used by Alembic.
revision = "dabcb6e76f84"
down_revision = "49e3cd329e26"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_column("game_session", "opponent_type")

    op.add_column(
        "game_config",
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
    op.drop_column("game_config", "opponent_type")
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
