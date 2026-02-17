"""add game config fields

Revision ID: 49e3cd329e26
Revises: 2967c767b42d
Create Date: 2025-03-31 08:22:46.282129

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.enums.emotion_content import EmotionContent

# revision identifiers, used by Alembic.
revision = "49e3cd329e26"
down_revision = "2967c767b42d"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "game_config",
        sa.Column(
            "player_wait_timeout", sa.Integer(), nullable=False, server_default="60"
        ),
    )
    op.add_column(
        "game_config",
        sa.Column(
            "player_wait_timeout_long",
            sa.Integer(),
            nullable=False,
            server_default="120",
        ),
    )
    op.add_column(
        "game_config",
        sa.Column(
            "ai_wait_timeout_from", sa.Integer(), nullable=False, server_default="60"
        ),
    )
    op.add_column(
        "game_config",
        sa.Column(
            "ai_wait_timeout_to", sa.Integer(), nullable=False, server_default="180"
        ),
    )
    op.add_column(
        "game_config",
        sa.Column(
            "need_imitate_human", sa.Boolean(), nullable=False, server_default="false"
        ),
    )
    sa.Enum(EmotionContent, name="emotion_content").create(op.get_bind())  # type: ignore
    op.add_column(
        "game_config",
        sa.Column(
            "emotion_content",
            sa.Enum(EmotionContent, name="emotion_content").with_variant(
                postgresql.ENUM(
                    EmotionContent,
                    name="emotion_content",
                    create_type=False,
                ),
                "postgresql",
            ),
            nullable=False,
            server_default=EmotionContent.VIDEO.name,
        ),
    )


def downgrade() -> None:
    op.drop_column("game_config", "player_wait_timeout")
    op.drop_column("game_config", "player_wait_timeout_long")
    op.drop_column("game_config", "ai_wait_timeout_from")
    op.drop_column("game_config", "ai_wait_timeout_to")
    op.drop_column("game_config", "need_imitate_human")
    op.drop_column("game_config", "emotion_content")
    sa.Enum(EmotionContent, name="emotion_content").drop(op.get_bind())  # type: ignore
