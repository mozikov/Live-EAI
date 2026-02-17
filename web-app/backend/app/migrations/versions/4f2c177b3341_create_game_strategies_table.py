"""create game_strategies table

Revision ID: 4f2c177b3341
Revises: 8626bdae4746
Create Date: 2024-08-21 16:55:40.632729

"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy import Enum
from sqlalchemy.dialects import postgresql

from app.enums.strategy_enum import StrategyEnum

# revision identifiers, used by Alembic.
revision = "4f2c177b3341"
down_revision = "8626bdae4746"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "game_strategy",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column(
            "game_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("game.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "playerA_strategy", Enum(StrategyEnum, name="strategy_enum"), nullable=False
        ),
        sa.Column(
            "playerB_strategy", Enum(StrategyEnum, name="strategy_enum"), nullable=False
        ),
        sa.Column("playerA_payoff", sa.Integer(), nullable=False),
        sa.Column("playerB_payoff", sa.Integer(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("game_strategy")
