"""create game round table

Revision ID: 579aa0cc92c2
Revises: e98ed16bc39b
Create Date: 2024-08-23 07:07:01.717141

"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

from app.enums.strategy_enum import StrategyEnum

# revision identifiers, used by Alembic.
revision = "579aa0cc92c2"
down_revision = "e98ed16bc39b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game_round",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "game_session_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("game_session.id"),
            nullable=False,
        ),
        sa.Column("round_number", sa.Integer(), nullable=False),
        sa.Column(
            "playerA_strategy",
            sa.Enum(StrategyEnum, name="strategy_enum").with_variant(
                postgresql.ENUM(
                    StrategyEnum,
                    name="strategy_enum",
                    create_type=False,
                ),
                "postgresql",
            ),
            nullable=True,
        ),
        sa.Column(
            "playerB_strategy",
            sa.Enum(StrategyEnum, name="strategy_enum").with_variant(
                postgresql.ENUM(
                    StrategyEnum,
                    name="strategy_enum",
                    create_type=False,
                ),
                "postgresql",
            ),
            nullable=True,
        ),
        sa.Column("playerA_payoff", sa.Integer(), nullable=True),
        sa.Column("playerB_payoff", sa.Integer(), nullable=True),
        sa.Column("playerA_emotion", sa.String(length=255), nullable=True),
        sa.Column("playerB_emotion", sa.String(length=255), nullable=True),
        sa.Column("playerA_decision_scratchpad", sa.Text(), nullable=True),
        sa.Column("playerB_decision_scratchpad", sa.Text(), nullable=True),
        sa.Column("playerA_move_time", sa.Float(), nullable=True),
        sa.Column("playerB_move_time", sa.Float(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("game_round")
