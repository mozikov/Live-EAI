import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.infrastructure.db import get_game_repository, get_user_repository
from app.infrastructure.depends import get_game_config_service
from app.infrastructure.security import get_current_user
from app.models.game.game_config_create import GameConfigCreate
from app.models.game.game_config_emotion_create import GameConfigEmotionCreate
from app.models.game.game_config_emotion_update import GameConfigEmotionUpdate
from app.models.game.game_config_update import GameConfigUpdate
from app.models.game.game_config_with_emotions_create import (
    GameConfigWIthEnotionsCreate,
)
from app.models.game.game_translation_create import GameTranslationCreate
from app.models.game.game_translation_update import GameTranslationUpdate
from app.models.game.game_with_config import GameWithConfig
from app.models.game.games_public import GamesPublic
from app.models.user.users_public import UsersPublic
from app.repositories.game_repository import GameRepository
from app.repositories.user_repository import UserRepository
from app.services.games.game_config_service import GameConfigService
from app.services.translation_manager import TranslationManager
from app.services.user.authorization_service import UserAuthorizationService

router = APIRouter(dependencies=[Depends(get_current_user)])


@router.get(
    "/games",
    dependencies=[Depends(UserAuthorizationService(["view games"]))],
    response_model=GamesPublic,
    summary="Retrieve a list of games",
    description="Returns a list of all available games",
)
def index(
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
) -> GamesPublic:
    games = game_repo.get_all_with_translations(tm.get_locale())

    return GamesPublic(data=games)


@router.get(
    "/games/{game_id}",
    dependencies=[Depends(UserAuthorizationService(["view games"]))],
    summary="Retrieve a specific game",
    description="Retrieves the game details by game ID",
)
def show(
    game_id: uuid.UUID,
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
) -> GameWithConfig:
    game = game_repo.get_by_id(game_id)

    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=tm._("Game not found")
        )

    return GameWithConfig.model_validate(game)


@router.post(
    "/games/{game_id}/translations",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_201_CREATED,
    summary="Store a new game translation",
    description="Creates a new translation for the specified game",
)
def store_game_translation(
    game_id: uuid.UUID,
    translation_data: GameTranslationCreate,
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=tm._("Game not found")
        )

    translation = game_repo.get_by_id_with_translation(
        game_id, translation_data.language
    )

    if translation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=tm._("Translation already exists"),
        )

    game_repo.create_translation(game=game, obj_in=translation_data)

    return None


@router.put(
    "/games/{game_id}/translations/{translation_id}",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_200_OK,
    summary="Update a game translation",
    description="Updates a specific game translation by its ID",
)
def update_game_translation(
    game_id: uuid.UUID,
    translation_id: uuid.UUID,
    translation_data: GameTranslationUpdate,
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    game_translation = game_repo.get_translation_by_id(translation_id)
    if not game or not game_translation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    if translation_data.language:
        translation = game_repo.get_by_id_with_translation(
            game_id, translation_data.language
        )
        if translation:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=tm._("Translation already exists"),
            )

    game_repo.update_translation(db_obj=game_translation, obj_in=translation_data)

    return None


@router.delete(
    "/games/{game_id}/translations/{translation_id}",
    dependencies=[Depends(UserAuthorizationService(["delete games"]))],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a game translation",
    description="Deletes a specific game translation by its ID",
)
def delete_game_translation(
    game_id: uuid.UUID,
    translation_id: uuid.UUID,
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    translation = game_repo.get_translation_by_id(translation_id)
    if not game or not translation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return game_repo.delete_translation(translation)


@router.post(
    "/games/{game_id}/configs",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_201_CREATED,
    summary="Store a new game configuration",
    description="Creates a new configuration for the specified game",
)
def store_game_config(
    game_id: uuid.UUID,
    config_data: GameConfigCreate,
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=tm._("Game not found")
        )

    game_repo.create_config(game=game, obj_in=config_data)

    return None


@router.post(
    "/games/{game_id}/configs/fill",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_201_CREATED,
    summary="Fill game configuration with data",
    description="Fills the game configuration with predefined data",
)
def fill_game_config(
    game_id: uuid.UUID,
    config_data: GameConfigWIthEnotionsCreate,
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
    game_config_service: GameConfigService = Depends(get_game_config_service),
) -> None:
    game = game_repo.get_by_id(game_id)
    if not game:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=tm._("Game not found")
        )

    game_cofigs = game_config_service.fill_game_cofigs(game_config=config_data)
    for config in game_cofigs:
        created_config = game_repo.create_config(game=game, obj_in=config)
        if config_data.emotions is not None:
            for emotion in config_data.emotions:
                game_repo.create_emotion(game_config=created_config, obj_in=emotion)

    return None


@router.put(
    "/games/{game_id}/configs/{config_id}",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_200_OK,
    summary="Update a game configuration",
    description="Updates a specific game configuration by its ID",
)
def update_game_config(
    game_id: uuid.UUID,
    config_id: uuid.UUID,
    config_data: GameConfigUpdate,
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    game_config = game_repo.get_config_by_id(config_id)
    if not game or not game_config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    game_repo.update_config(db_obj=game_config, obj_in=config_data)

    return None


@router.delete(
    "/games/{game_id}/configs/{config_id}",
    dependencies=[Depends(UserAuthorizationService(["delete games"]))],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a game configuration",
    description="Deletes a specific game configuration by its ID",
)
def delete_game_config(
    game_id: uuid.UUID,
    config_id: uuid.UUID,
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    game_config = game_repo.get_config_by_id(config_id)
    if not game or not game_config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return game_repo.delete_config(config=game_config)


@router.post(
    "/games/{game_id}/configs/{config_id}/emotions",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_201_CREATED,
    summary="Store a new emotion for a game configuration",
    description="Creates a new emotion for the specified game configuration",
)
def store_game_config_emotion(
    game_id: uuid.UUID,
    config_id: uuid.UUID,
    emotion_data: GameConfigEmotionCreate,
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    game_config = game_repo.get_config_by_id(config_id)
    if not game or not game_config:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    game_repo.create_emotion(game_config=game_config, obj_in=emotion_data)

    return None


@router.put(
    "/games/{game_id}/configs/{config_id}/emotions/{emotion_id}",
    dependencies=[Depends(UserAuthorizationService(["edit games"]))],
    status_code=status.HTTP_200_OK,
    summary="Update an emotion for a game configuration",
    description="Updates a specific emotion by its ID for the specified game configuration",
)
def update_game_config_emotion(
    game_id: uuid.UUID,
    config_id: uuid.UUID,
    emotion_id: uuid.UUID,
    emotion_data: GameConfigEmotionUpdate,
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    game_config = game_repo.get_config_by_id(config_id)
    game_config_emotion = game_repo.get_emotion_by_id(emotion_id)
    if not game or not game_config or not game_config_emotion:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    game_repo.update_emotion(db_obj=game_config_emotion, obj_in=emotion_data)

    return None


@router.delete(
    "/games/{game_id}/configs/{config_id}/emotions/{emotion_id}",
    dependencies=[Depends(UserAuthorizationService(["delete games"]))],
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an emotion from a game configuration",
    description="Deletes a specific emotion by its ID from the specified game configuration",
)
def delete_game_config_emotion(
    game_id: uuid.UUID,
    config_id: uuid.UUID,
    emotion_id: uuid.UUID,
    game_repo: GameRepository = Depends(get_game_repository),
) -> None:
    game = game_repo.get_by_id(game_id)
    game_config = game_repo.get_config_by_id(config_id)
    game_config_emotion = game_repo.get_emotion_by_id(emotion_id)
    if not game or not game_config or not game_config_emotion:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return game_repo.delete_emotion(emotion=game_config_emotion)


@router.get(
    "/users",
    dependencies=[Depends(UserAuthorizationService(["view users"]))],
    response_model=UsersPublic,
    summary="Retrieve a list of users",
    description="Returns a list of all users",
)
def read_users(user_repo: UserRepository = Depends(get_user_repository)) -> UsersPublic:
    """
    Retrieve users.
    """

    users = user_repo.get_all()

    return UsersPublic(data=users)
