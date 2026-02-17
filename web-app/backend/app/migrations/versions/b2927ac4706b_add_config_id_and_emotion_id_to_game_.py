"""add config_id and emotion id to game_session table

Revision ID: b2927ac4706b
Revises: e5dbe00cd946
Create Date: 2025-02-10 08:28:19.475505

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

# revision identifiers, used by Alembic.
revision = "b2927ac4706b"
down_revision = "e5dbe00cd946"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "game_session",
        sa.Column("config_id", UUID, sa.ForeignKey("game_config.id"), nullable=True),
    )
    op.add_column(
        "game_session",
        sa.Column(
            "emotion_id", UUID, sa.ForeignKey("game_config_emotion.id"), nullable=True
        ),
    )


def downgrade() -> None:
    op.drop_column("game_session", "config_id")
    op.drop_column("game_session", "emotion_id")
