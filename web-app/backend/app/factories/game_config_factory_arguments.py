import uuid
from typing import TypedDict

from typing_extensions import NotRequired

from app.enums.avatar_type import AvatarType
from app.enums.emotion_content import EmotionContent
from app.enums.opponent_type import OpponentType


class KwargsArguments(TypedDict):
    id: NotRequired[uuid.UUID]
    game_id: NotRequired[uuid.UUID]
    n_steps: NotRequired[int]
    games_played: NotRequired[int]
    need_check_emotions: NotRequired[bool]
    need_demonstrate_emotions: NotRequired[bool]
    memorize_seen_emotions: NotRequired[bool]
    memorize_demonstrated_emotions: NotRequired[bool]
    games_played_limit: NotRequired[int]
    player_wait_timeout: NotRequired[int]
    player_wait_timeout_long: NotRequired[int]
    ai_wait_timeout_from: NotRequired[int]
    ai_wait_timeout_to: NotRequired[int]
    need_imitate_human: NotRequired[bool]
    emotion_content: NotRequired[EmotionContent]
    opponent_type: NotRequired[OpponentType]
    avatar_type: NotRequired[AvatarType]
