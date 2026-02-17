"""create game table

Revision ID: 8626bdae4746
Revises: e2412789c190
Create Date: 2024-08-21 16:18:33.300959

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy import Enum
from sqlalchemy.dialects import postgresql

from app.enums.games_enum import GamesEnum

# revision identifiers, used by Alembic.
revision = "8626bdae4746"
down_revision = "e2412789c190"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "name",
            Enum(GamesEnum, name="games_enum"),
            nullable=False,
            unique=True,
        ),
    )

    op.create_table(
        "game_translation",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "game_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("game.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("language", sa.String(length=10), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
    )

    op.create_unique_constraint(
        "uq_game_translation_game_id_language",
        "game_translation",
        ["game_id", "language"],
    )


def downgrade() -> None:
    op.drop_table("game_translation")
    op.drop_table("game")
