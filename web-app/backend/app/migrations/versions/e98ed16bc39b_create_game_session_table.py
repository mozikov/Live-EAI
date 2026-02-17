"""create game session table

Revision ID: e98ed16bc39b
Revises: 4f2c177b3341
Create Date: 2024-08-23 07:00:37.163670

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "e98ed16bc39b"
down_revision = "4f2c177b3341"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game_session",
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
            nullable=False,
        ),
        sa.Column("game_ws_id", sa.String(length=255), nullable=True),
        sa.Column(
            "player_a_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("user.id"),
            nullable=True,
        ),
        sa.Column(
            "player_b_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("user.id"),
            nullable=True,
        ),
        sa.Column("start_time", sa.DateTime(), nullable=True),
        sa.Column("end_time", sa.DateTime(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("game_session")
