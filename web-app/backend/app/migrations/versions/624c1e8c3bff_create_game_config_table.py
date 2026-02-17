"""create game config table

Revision ID: 624c1e8c3bff
Revises: 810c44dd55ab
Create Date: 2024-09-11 11:24:47.855652

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "624c1e8c3bff"
down_revision = "810c44dd55ab"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game_config",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "game_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("game.id"),
            nullable=True,
        ),
        sa.Column("n_steps", sa.Integer(), nullable=True),
        sa.Column("games_played", sa.Integer(), server_default=sa.text("0")),
        sa.Column("games_played_limit", sa.Integer(), nullable=True),
        sa.Column("need_check_emotions", sa.Boolean(), nullable=True),
        sa.Column("need_demonstrate_emotions", sa.Boolean(), nullable=True),
        sa.Column("memorize_seen_emotions", sa.Boolean(), nullable=True),
        sa.Column("memorize_demonstrated_emotions", sa.Boolean(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("game_config")
