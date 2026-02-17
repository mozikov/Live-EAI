"""add check_player_ids_not_equal constraint to game_session

Revision ID: e5dbe00cd946
Revises: 0a0cf502361c
Create Date: 2025-01-31 15:16:26.555282

"""

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision = "e5dbe00cd946"
down_revision = "0a0cf502361c"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_check_constraint(
        "check_player_ids_not_equal",
        "game_session",
        sa.text("player_a_id <> player_b_id"),
    )


def downgrade() -> None:
    op.drop_constraint("check_player_ids_not_equal", "game_session", type_="check")
