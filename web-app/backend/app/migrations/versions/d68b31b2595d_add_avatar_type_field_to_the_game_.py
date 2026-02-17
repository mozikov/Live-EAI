"""add avatar_type field to the game_config table

Revision ID: d68b31b2595d
Revises: dabcb6e76f84
Create Date: 2025-05-22 07:46:54.994267

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.enums.avatar_type import AvatarType

# revision identifiers, used by Alembic.
revision = "d68b31b2595d"
down_revision = "dabcb6e76f84"
branch_labels = None
depends_on = None


def upgrade() -> None:
    sa.Enum(AvatarType, name="avatar_type").create(op.get_bind())  # type: ignore
    op.add_column(
        "game_config",
        sa.Column(
            "avatar_type",
            sa.Enum(AvatarType, name="avatar_type").with_variant(
                postgresql.ENUM(
                    AvatarType,
                    name="avatar_type",
                    create_type=False,
                ),
                "postgresql",
            ),
            nullable=False,
            server_default=AvatarType.BOT.name,
        ),
    )


def downgrade() -> None:
    op.drop_column("game_config", "avatar_type")
    sa.Enum(AvatarType, name="avatar_type").drop(op.get_bind())  # type: ignore
