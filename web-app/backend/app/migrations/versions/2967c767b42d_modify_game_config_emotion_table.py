"""Modify game_config_emotion table

Revision ID: 2967c767b42d
Revises: c2ffc5301dd5
Create Date: 2025-03-31 07:59:54.705028

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "2967c767b42d"
down_revision = "c2ffc5301dd5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "game_config_emotion",
        sa.Column("emotion_a", sa.String(255), nullable=True, server_default=""),
    )
    op.add_column(
        "game_config_emotion",
        sa.Column("emotion_b", sa.String(255), nullable=True, server_default=""),
    )

    op.execute("UPDATE game_config_emotion SET emotion_a = title, emotion_b = title")

    op.drop_column("game_config_emotion", "title")
    op.drop_column("game_config_emotion", "video")
    op.drop_column("game_config_emotion", "audio")
    op.drop_column("game_config_emotion", "text")


def downgrade() -> None:
    op.add_column("game_config_emotion", sa.Column("title", sa.String(), nullable=True))
    op.execute("UPDATE game_config_emotion SET title = emotion_a")
    op.drop_column("game_config_emotion", "emotion_a")
    op.drop_column("game_config_emotion", "emotion_b")
    op.add_column("game_config_emotion", sa.Column("video", sa.String(), nullable=True))
    op.add_column("game_config_emotion", sa.Column("audio", sa.String(), nullable=True))
    op.add_column("game_config_emotion", sa.Column("text", sa.String(), nullable=True))
