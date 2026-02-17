"""Add video, audio, text to game_config_emotion

Revision ID: c2ffc5301dd5
Revises: 6bcd17f5d2d1
Create Date: 2025-03-17 13:57:21.451861

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "c2ffc5301dd5"
down_revision = "6bcd17f5d2d1"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "game_config_emotion", sa.Column("video", sa.String(length=255), nullable=True)
    )
    op.add_column(
        "game_config_emotion", sa.Column("audio", sa.String(length=255), nullable=True)
    )
    op.add_column("game_config_emotion", sa.Column("text", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("game_config_emotion", "video")
    op.drop_column("game_config_emotion", "audio")
    op.drop_column("game_config_emotion", "text")
