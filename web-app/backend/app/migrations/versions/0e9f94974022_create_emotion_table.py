"""create emotion table

Revision ID: 0e9f94974022
Revises: 624c1e8c3bff
Create Date: 2024-09-11 11:36:26.421831

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = "0e9f94974022"
down_revision = "624c1e8c3bff"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game_config_emotion",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "game_config_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("game_config.id"),
            nullable=True,
        ),
        sa.Column("title", sa.String(length=255), nullable=True),
        sa.Column("prompt", sa.Text(), nullable=True),
        sa.Column("games_played", sa.Integer(), server_default=sa.text("0")),
        sa.Column("games_played_limit", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("game_config_emotion")
