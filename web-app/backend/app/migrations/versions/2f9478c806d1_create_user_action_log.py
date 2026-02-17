"""create user_action_log

Revision ID: 2f9478c806d1
Revises: d68b31b2595d
Create Date: 2026-02-04 22:48:34.439952

"""
from alembic import op
import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision = '2f9478c806d1'
down_revision = 'd68b31b2595d'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "user_action_log",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("session_id", sa.String(length=64), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("user.id"), nullable=False),
        sa.Column("action", sa.String(length=128), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("meta", postgresql.JSONB(), nullable=True),
    )

    op.create_index("ix_user_action_log_session_id", "user_action_log", ["session_id"])
    op.create_index("ix_user_action_log_user_id", "user_action_log", ["user_id"])
    op.create_index("ix_user_action_log_ts", "user_action_log", ["ts"])


def downgrade() -> None:
    op.drop_index("ix_user_action_log_ts", table_name="user_action_log")
    op.drop_index("ix_user_action_log_user_id", table_name="user_action_log")
    op.drop_index("ix_user_action_log_session_id", table_name="user_action_log")
    op.drop_table("user_action_log")
