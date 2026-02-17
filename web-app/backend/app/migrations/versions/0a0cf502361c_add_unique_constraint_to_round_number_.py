"""add unique constraint to round_number per session

Revision ID: 0a0cf502361c
Revises: a6ac6c845f99
Create Date: 2025-01-22 18:12:45.411764

"""

from alembic import op

# revision identifiers, used by Alembic.
revision = "0a0cf502361c"
down_revision = "a6ac6c845f99"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_session_round_number", "game_round", ["game_session_id", "round_number"]
    )


def downgrade() -> None:
    op.drop_constraint("uq_session_round_number", "game_round", type_="unique")
