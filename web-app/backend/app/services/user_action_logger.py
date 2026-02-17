from datetime import datetime

from app.infrastructure.logging_config import logger
from app.models.telemetry.user_action_log import UserActionLog


def log_action(db, session_id: str, user_id, action: str, meta: dict | None = None) -> None:
    try:
        db.add(
            UserActionLog(
                session_id=session_id,
                user_id=user_id,
                action=action,
                ts=datetime.utcnow(),   # <- ВАЖНО: не None
                meta=meta,
            )
        )
        db.commit()
    except Exception as e:
        db.rollback()  # <- ВАЖНО: иначе сессия в PendingRollback и всё ломается
        logger.error(f"Action log failed: {e}")
