import asyncio
import copy
import random
import uuid
from typing import Annotated, Any

import websockets
from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.encoders import jsonable_encoder

from app.enums.emotion_content import EmotionContent
from app.enums.games_enum import GamesEnum
from app.enums.kuhn_poker_action import KuhnPokerActionEnum
from app.enums.opponent_type import OpponentType
from app.enums.strategy_enum import StrategyEnum
from app.infrastructure.config import settings
from app.infrastructure.db import get_game_repository
from app.infrastructure.logging_config import logger
from app.infrastructure.security import CurrentUser
from app.models.game.games_public import GamesPublic
from app.repositories.game_repository import GameRepository
from app.schemas.debug_panel_schema import DebugPanelSchema, DebugSocketConnections
from app.services.agents.agent import AgentServiceAbstract
from app.services.agents.agent_openai import AgentOpenaiService
from app.services.game_manager import GameManager
from app.services.games.actions import GameState, SequentialAction
from app.services.games.battle_of_sexes_service import BattleOfSexesService
from app.services.games.kuhn_poker_service import KuhnPokerService
from app.services.games.prisoners_dilemma_service import PrisonersDilemmaService
from app.services.kuhn_poker_state_manager import (
    get_kuhn_poker_manager,
    remove_kuhn_poker_manager,
)
from app.services.liars_dice_state_manager import (
    LiarsDiceActionEnum,
    get_liars_dice_manager,
    remove_liars_dice_manager,
)
from app.services.ultimatum_state_manager import (
    get_ultimatum_manager,
    remove_ultimatum_manager,
)
from app.enums.ultimatum_action import UltimatumPhase, UltimatumResponseEnum
from app.services.games.liars_dice_service import LiarsDiceService
from app.services.games.ultimatum_service import UltimatumService
from app.services.games.actions import LiarsDiceAction, UltimatumProposalAction, UltimatumResponseAction
from app.services.translation_manager import TranslationManager
from app.services.user.authorization_service import UserAuthorizationService
from app.services.ws_connection_manager import ws_conn_manager

from app.services.user_action_logger import log_action


router = APIRouter()


@router.get(
    "/",
    name="available_games",
    dependencies=[Depends(UserAuthorizationService(["view games"]))],
    response_model=GamesPublic,
    summary="A list of all available games",
    description="Fetches a list of all available games",
)
def available_games(
    tm: Annotated[TranslationManager, Depends()],
    game_repo: GameRepository = Depends(get_game_repository),
) -> GamesPublic:
    games = game_repo.get_all_with_translations(tm.get_locale())

    return GamesPublic(data=games)


@router.get(
    "/find/{game}",
    name="find_game",
    response_model=str,
    summary="Find or create a game session",
    description="Finds an existing game session for the current user, or creates a new session if one doesn't exist",
    responses={
        200: {
            "description": "ID of the found or newly created game session.",
            "content": {
                "application/json": {"example": "a6ee2c963e8181a21edd5dd5ae73af1e"}
            },
        }
    },
)
def find_game(
    game: GamesEnum,
    current_user: CurrentUser,
    manager: Annotated[GameManager, Depends()],
) -> str:
    return manager.find_game(current_user, game)


@router.websocket("/play/{game_ws_id}/{user_id}")
async def play(
    websocket: WebSocket,
    game_ws_id: str,
    user_id: uuid.UUID,
    game_manager: Annotated[GameManager, Depends()],
    agent: Annotated[AgentOpenaiService, Depends()],
    tm: Annotated[TranslationManager, Depends()],
) -> None:
    if len(game_ws_id) != 32:
        logger.info(f"Закрыли вебсокет для {game_ws_id=}")
        await websocket.close()
        raise HTTPException(status_code=400, detail="Invalid game_ws_id format")

    try:
        game_manager.init_game_session(game_ws_id, user_id)
    except RuntimeError:
        await ws_conn_manager.send_personal_message(
            {"type": "error", "content": tm._("The game is not initialized")},
            websocket,
        )
        await ws_conn_manager.close_all_connections(game_ws_id)
        return

    use_bot = False
    bot_game_manager = None

    base_url = settings.FRONTEND_HOST.rstrip("/")
    game_manager.avatar_url = (
        f"{base_url}/static/avatars/{game_manager.avatar_type.value}"
    )

    user = game_manager.get_user()
    log_msg = f"User {user_id} connected to the game {game_ws_id} {user.email}"
    logger.info(log_msg)
    ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

    websocket.user_email = user.email  # type: ignore
    await ws_conn_manager.connect(game_ws_id, websocket)

    # лог старта видео
    try:
        log_action(game_manager.session, game_ws_id, user_id, "video.start")
    except Exception as e:
        logger.error(f"Action log failed on connect: {e}")

    logger.info(f"Connected to the game {game_ws_id} {user.email}")

    log_msg = (
        f"Началась игра {game_ws_id}"
        f" в которой количество раундов {game_manager.max_rounds}"
    )
    logger.info(log_msg)
    ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

    await ws_conn_manager.send_personal_message(
        {
            "type": "emotion",
            "content": EmotionContent.get_emotion_content(game_manager),
        },
        websocket,
    )

    await ws_conn_manager.send_personal_message(
        {
            "type": "avatar",
            "content": game_manager.avatar_type.value,
        },
        websocket,
    )

    try:
        log_msg = f"Game {game_ws_id} {user.email}. Send waiting msg."
        logger.info(log_msg)
        ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

        await ws_conn_manager.send_personal_message(
            {
                "type": "wait_players",
                "content": "Waiting for another player to connect.",
            },
            websocket,
        )

        try:
            log_msg = f"Game {game_ws_id} {user.email}. Wait for connections"
            logger.info(log_msg)
            ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

            """
            Таймаут зависит от типа соперника
            """
            opponent_type = game_manager.opponent_type
            wait_time = opponent_type.get_wait_time(
                ai_wait_timeout_from=game_manager.ai_wait_timeout_from,
                ai_wait_timeout_to=game_manager.ai_wait_timeout_to,
                player_wait_timeout_long=game_manager.player_wait_timeout_long,
                player_wait_timeout=game_manager.player_wait_timeout,
                need_imitate_human=game_manager.need_imitate_human,
            )
            await ws_conn_manager.wait_for_connections(game_ws_id, websocket, wait_time)

            log_msg = f"Game {game_ws_id} {user.email}. Wait for handshakes"
            logger.info(log_msg)
            ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

            await game_manager.waiting_session_filling(wait_time)
        except asyncio.TimeoutError:
            if (
                game_manager.opponent_type == OpponentType.HUMAN
                and not game_manager.need_imitate_human
            ):
                raise RuntimeError(tm._("Game not found."))

            match game_manager.get_game_name():
                case GamesEnum.PRISONER.value:
                    game_service = PrisonersDilemmaService()
                case GamesEnum.BOS.value:
                    game_service = BattleOfSexesService()  # type: ignore
                case GamesEnum.KUHN.value:
                    game_service = KuhnPokerService()  # type: ignore
                case GamesEnum.LIARS_DICE.value:
                    game_service = LiarsDiceService()  # type: ignore
                case GamesEnum.ULTIMATUM.value:
                    game_service = UltimatumService()  # type: ignore
                case _:
                    logger.error(
                        f"Initializing game error: unknown game {game_manager.get_game_name()}. "
                        f"game_ws_id: {game_ws_id} user email: {user.email}"
                    )
                    raise RuntimeError(tm._("The game is not initialized"))

            bot_game_manager = copy.copy(game_manager)
            bot_game_manager.init_game_session(game_ws_id, agent.get_id())
            bot_game_manager.set_agent(agent)
            bot_game_manager.start_game()
            agent.set_game_manager(bot_game_manager)
            agent.set_game_service(game_service)
            agent.init()
            use_bot = True

            log_msg = f"Game {game_ws_id} {user.email} use bot"
            logger.info(log_msg)
            ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

        log_msg = f"Start game {game_ws_id} {user.email}"
        logger.info(log_msg)
        ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

        game_manager.start_game()

        # Check if this is a sequential game
        game_name = game_manager.get_game_name()
        is_kuhn_poker = game_name == GamesEnum.KUHN.value
        is_liars_dice = game_name == GamesEnum.LIARS_DICE.value
        is_ultimatum = game_name == GamesEnum.ULTIMATUM.value

        while True:
            if is_kuhn_poker:
                await handle_kuhn_poker_turn(
                    websocket, game_ws_id, game_manager, agent, use_bot
                )
            elif is_liars_dice:
                await handle_liars_dice_turn(
                    websocket, game_ws_id, game_manager, agent, use_bot
                )
            elif is_ultimatum:
                await handle_ultimatum_turn(
                    websocket, game_ws_id, game_manager, agent, use_bot
                )
            else:
                await handle_turn(websocket, game_manager, agent, use_bot, bot_game_manager)

            if game_manager.stop_game():
                # Cleanup sequential game state if needed
                if is_kuhn_poker:
                    kuhn_manager = get_kuhn_poker_manager(game_ws_id)
                    results = {
                        "playerA_payoff": kuhn_manager.total_score_player_a,
                        "playerB_payoff": kuhn_manager.total_score_player_b,
                    }
                    remove_kuhn_poker_manager(game_ws_id)
                elif is_liars_dice:
                    liars_manager = get_liars_dice_manager(game_ws_id)
                    # Determine winner based on remaining dice
                    if liars_manager.total_dice_player_a > 0:
                        final_winner = "player_a"
                    else:
                        final_winner = "player_b"
                    results = {
                        "playerA_payoff": liars_manager.total_dice_player_a,
                        "playerB_payoff": liars_manager.total_dice_player_b,
                        "final_winner": final_winner,
                    }
                    remove_liars_dice_manager(game_ws_id)
                elif is_ultimatum:
                    ultimatum_manager = get_ultimatum_manager(game_ws_id)
                    results = {
                        "playerA_payoff": ultimatum_manager.total_score_proposer,
                        "playerB_payoff": ultimatum_manager.total_score_responder,
                    }
                    remove_ultimatum_manager(game_ws_id)
                else:
                    results = game_manager.get_game_results()

                await ws_conn_manager.broadcast(
                    game_ws_id,
                    {
                        "type": "game_over",
                        "content": results,
                    },
                )
                ws_conn_manager.disconnect(game_ws_id, websocket)

                log_msg = f"game over {game_ws_id} {user.email}"
                logger.info(log_msg)
                ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

                break

    except WebSocketDisconnect:
        log_msg = f"User disconnected from the game {game_ws_id} {user.email}"
        logger.info(log_msg)
        ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)

        await ws_conn_manager.broadcast(
            game_ws_id,
            {
                "type": "disconnected",
                "content": tm._("The player disconnected from the game"),
            },
        )
        ws_conn_manager.disconnect(game_ws_id, websocket)
    except websockets.exceptions.ConnectionClosedOK:
        log_msg = f"User disconnected from the game {game_ws_id} {user.email}"
        logger.info(log_msg)
        await ws_conn_manager.broadcast(
            game_ws_id,
            {
                "type": "disconnected",
                "content": tm._("The player disconnected from the game"),
            },
        )
    except Exception as e:
        log_msg = (
            f"Unexpected error during the game {game_ws_id} {user.email}. Error: {e}"
            f"Exception type: {type(e)}"
        )
        logger.error(log_msg)
        ws_conn_manager.append_logs_stdout(game_ws_id, user.email, log_msg)
        content = jsonable_encoder({"type": "error", "content": str(e)})
        await ws_conn_manager.broadcast(game_ws_id, content)
    finally:
        await ws_conn_manager.close_all_connections(game_ws_id)

        # лог конца игры
        try:
            log_action(game_manager.session, game_ws_id, user_id, "video.stop")
        except Exception as e:
            logger.error(f"Action log failed on game_over: {e}")


async def handle_turn(
    websocket: WebSocket,
    game_manager: GameManager,
    agent: AgentServiceAbstract,
    use_bot: bool,
    bot_game_manager: GameManager | None = None,
) -> None:
    await ws_conn_manager.send_personal_message(
        {
            "type": "move",
            "content": {
                "user_position": game_manager.get_user_session_position(),
                "current_round_number": game_manager.get_current_round_number(),
                "is_play_with_ai": use_bot,
                "opponent_type": game_manager.opponent_type.value,
                "need_imitate_human": game_manager.need_imitate_human,
            },
        },
        websocket,
    )

    data = await websocket.receive_json()
    # end = time.time()  # noqa: F841
    # start = time.time()  # noqa: F841
    # game_manager.add_move_time(round(end - start, 1))

    strategy = data.get("strategy", "")
    emotion = data.get("emotion", "")

    # лог действия пользователя
    try:
        if strategy:
            log_action(game_manager.session, game_manager.game_session.game_ws_id, game_manager.get_user().id, f"move.{strategy}")  # type: ignore
        if emotion:
            log_action(game_manager.session, game_manager.game_session.game_ws_id, game_manager.get_user().id, f"emotion.{emotion}")  # type: ignore
    except Exception as e:
        logger.error(f"Action log failed on move: {e}")

    game_manager.make_move(StrategyEnum.from_value(strategy), emotion)

    await ws_conn_manager.send_personal_message(
        {"type": "wait", "content": "Waiting for all players to make moves"},
        websocket,
    )

    if use_bot and bot_game_manager:
        await agent.make_move()

    await handle_results(websocket, game_manager, agent, use_bot)


async def handle_results(
    websocket: WebSocket,
    game_manager: GameManager,
    agent: AgentServiceAbstract,
    use_bot: bool,
) -> None:
    results = await game_manager.get_round_results(websocket)
    game_history = game_manager.get_game_history()

    if use_bot:
        agent.add_results(results)

    await ws_conn_manager.send_personal_message(
        {
            "type": "results",
            "content": {"round_results": results, "game_history": game_history},
        },
        websocket,
    )


async def handle_kuhn_poker_turn(
    websocket: WebSocket,
    game_ws_id: str,
    game_manager: GameManager,
    agent: AgentServiceAbstract,
    use_bot: bool,
) -> None:
    """Handle a complete Kuhn Poker round with sequential turns."""
    kuhn_manager = get_kuhn_poker_manager(game_ws_id)
    round_number = game_manager.get_current_round_number()

    # Start new round
    kuhn_manager.start_new_round(round_number)

    is_player_a = game_manager.get_user_session_position() == "player_a"

    # Sequential turn handling
    while not kuhn_manager.is_round_finished():
        whose_turn = kuhn_manager.whose_turn()

        if whose_turn is None:
            break

        is_human_turn = (whose_turn == "player_a" and is_player_a) or (
            whose_turn == "player_b" and not is_player_a
        )

        if is_human_turn:
            # Human player's turn
            move_data = kuhn_manager.get_move_data_for_player(is_player_a)

            await ws_conn_manager.send_personal_message(
                {
                    "type": "move",
                    "content": {
                        "user_position": game_manager.get_user_session_position(),
                        "current_round_number": round_number,
                        "is_play_with_ai": use_bot,
                        "opponent_type": game_manager.opponent_type.value,
                        "need_imitate_human": game_manager.need_imitate_human,
                        # Kuhn Poker specific fields
                        "card": move_data["card"],
                        "pot": move_data["pot"],
                        "player_bet": move_data["player_bet"],
                        "opponent_bet": move_data["opponent_bet"],
                        "available_actions": move_data["available_actions"],
                    },
                },
                websocket,
            )

            data = await websocket.receive_json()
            action_str = data.get("action", "")
            emotion = data.get("emotion", "")

            try:
                action = KuhnPokerActionEnum.from_value(action_str)
                player = "player_a" if is_player_a else "player_b"
                kuhn_manager.process_action(player, action)

                # Store emotion if provided
                if emotion:
                    game_manager.add_emotion_and_scratchpad(emotion, "")

            except ValueError as e:
                logger.error(f"Invalid Kuhn Poker action: {e}")
                raise

        else:
            # AI/Bot turn
            if use_bot:
                bot_is_player_a = not is_player_a
                bot_player = "player_a" if bot_is_player_a else "player_b"
                available = kuhn_manager.get_available_actions_for_player(bot_is_player_a)

                if available:
                    # Build GameState for the agent
                    move_data = kuhn_manager.get_move_data_for_player(bot_is_player_a)
                    action_seq = kuhn_manager.current_round.action_sequence if kuhn_manager.current_round else []
                    state = GameState(
                        round_number=round_number,
                        player_position=bot_player,
                        is_player_a=bot_is_player_a,
                        game_specific_data={
                            "card": move_data["card"],
                            "pot": move_data["pot"],
                            "player_bet": move_data["player_bet"],
                            "opponent_bet": move_data["opponent_bet"],
                            "action_sequence": action_seq,
                        },
                        available_actions=[a.value for a in available],
                    )

                    # Get action from agent (LLM or random based on settings)
                    action = await agent.make_sequential_move(state)

                    if isinstance(action, SequentialAction):
                        kuhn_manager.process_action(bot_player, action.action_type)
                        logger.info(f"Bot played: {action.action_type.value}")

                        # Store bot's emotion directly in playerB_emotion
                        if action.emotion:
                            current_round = game_manager.current_round
                            if current_round:
                                current_round.playerB_emotion = action.emotion
                                current_round.playerB_decision_scratchpad = action.scratchpad or ""
                                game_manager.session.add(current_round)
                                game_manager.session.commit()

        # Send wait message if game continues
        if not kuhn_manager.is_round_finished():
            await ws_conn_manager.send_personal_message(
                {"type": "wait", "content": "Processing..."},
                websocket,
            )
            await asyncio.sleep(0.5)  # Small delay for UI

    # Round finished - get results
    results = kuhn_manager.get_round_results()

    # Mark the round as completed in GameManager so next round number increments
    # We use StrategyEnum.COOPERATE as a placeholder since Kuhn Poker uses different actions
    current_round = game_manager.current_round
    if current_round:
        current_round.playerA_strategy = StrategyEnum.COOPERATE  # Placeholder to mark completion
        current_round.playerB_strategy = StrategyEnum.COOPERATE  # Placeholder to mark completion
        current_round.playerA_payoff = results.get("playerA_payoff", 0)
        current_round.playerB_payoff = results.get("playerB_payoff", 0)
        game_manager.session.add(current_round)
        game_manager.session.commit()

    # Use LLM emotion if available, fallback to mock based on payoff
    base_url = settings.FRONTEND_HOST.rstrip("/")
    current_round = game_manager.current_round
    bot_emotion = current_round.playerB_emotion if current_round and current_round.playerB_emotion else None
    if not bot_emotion or bot_emotion == "none":
        bot_payoff = results.get("playerB_payoff", 0)
        bot_emotion = "happiness" if bot_payoff > 0 else random.choice(["sadness", "anger"])
    avatar_url = f"{base_url}/static/avatars/{game_manager.avatar_type.value}/{bot_emotion}.mp4"
    results["avatar_url"] = avatar_url
    results["playerB_emotion"] = bot_emotion

    # Add results to bot's history if using bot
    if use_bot:
        agent.add_results(results)

    # Send results to client
    await ws_conn_manager.send_personal_message(
        {
            "type": "results",
            "content": {
                "round_results": results,
                "game_history": [r.to_dict() for r in kuhn_manager.round_history],
            },
        },
        websocket,
    )


async def handle_liars_dice_turn(
    websocket: WebSocket,
    game_ws_id: str,
    game_manager: GameManager,
    agent: AgentServiceAbstract,
    use_bot: bool,
) -> None:
    """Handle a complete Liar's Dice round with sequential turns."""
    liars_manager = get_liars_dice_manager(game_ws_id)
    round_number = game_manager.get_current_round_number()

    # Start new round
    liars_manager.start_new_round(round_number)

    is_player_a = game_manager.get_user_session_position() == "player_a"

    # Sequential turn handling
    while not liars_manager.is_round_finished():
        whose_turn = liars_manager.whose_turn()

        if whose_turn is None:
            break

        is_human_turn = (whose_turn == "player_a" and is_player_a) or (
            whose_turn == "player_b" and not is_player_a
        )

        if is_human_turn:
            # Human player's turn
            move_data = liars_manager.get_move_data_for_player(is_player_a)

            await ws_conn_manager.send_personal_message(
                {
                    "type": "move",
                    "content": {
                        "user_position": game_manager.get_user_session_position(),
                        "current_round_number": round_number,
                        "is_play_with_ai": use_bot,
                        "opponent_type": game_manager.opponent_type.value,
                        "need_imitate_human": game_manager.need_imitate_human,
                        # Liar's Dice specific fields
                        "player_dice": move_data["player_dice"],
                        "player_dice_count": move_data["player_dice_count"],
                        "opponent_dice_count": move_data["opponent_dice_count"],
                        "total_dice": move_data["total_dice"],
                        "current_bid": move_data["current_bid"],
                        "bidder": move_data["bidder"],
                        "available_actions": move_data["available_actions"],
                    },
                },
                websocket,
            )

            data = await websocket.receive_json()
            action_type = data.get("action_type", "")
            emotion = data.get("emotion", "")

            try:
                player = "player_a" if is_player_a else "player_b"

                if action_type == "bid":
                    quantity = data.get("quantity", 1)
                    face_value = data.get("face_value", 1)
                    liars_manager.process_bid(player, quantity, face_value)
                elif action_type == "challenge":
                    liars_manager.process_challenge(player)
                else:
                    raise ValueError(f"Invalid action type: {action_type}")

                # Store emotion if provided
                if emotion:
                    game_manager.add_emotion_and_scratchpad(emotion, "")

            except ValueError as e:
                logger.error(f"Invalid Liar's Dice action: {e}")
                raise

        else:
            # AI/Bot turn
            if use_bot:
                bot_is_player_a = not is_player_a
                bot_player = "player_a" if bot_is_player_a else "player_b"
                available = liars_manager.get_available_actions_for_player(bot_is_player_a)

                if available:
                    # Build GameState for the agent
                    move_data = liars_manager.get_move_data_for_player(bot_is_player_a)
                    current_bid = liars_manager.current_round.current_bid if liars_manager.current_round else None

                    state = GameState(
                        round_number=round_number,
                        player_position=bot_player,
                        is_player_a=bot_is_player_a,
                        game_specific_data={
                            "player_dice": move_data["player_dice"],
                            "player_dice_count": move_data["player_dice_count"],
                            "opponent_dice_count": move_data["opponent_dice_count"],
                            "current_bid": current_bid,
                            "bidder": move_data["bidder"],
                            "is_terminal": False,
                        },
                        available_actions=[a.value for a in available],
                    )

                    # Get action from agent (LLM or random based on settings)
                    action = await agent.make_sequential_move(state)

                    if isinstance(action, LiarsDiceAction):
                        if action.action_type == LiarsDiceActionEnum.BID:
                            liars_manager.process_bid(
                                bot_player,
                                action.quantity or 1,
                                action.face_value or 1
                            )
                            logger.info(
                                f"Bot bid: {action.quantity}x{action.face_value}"
                            )
                        else:
                            liars_manager.process_challenge(bot_player)
                            logger.info("Bot challenged")

                        # Store bot's emotion directly in playerB_emotion
                        if action.emotion:
                            current_round = game_manager.current_round
                            if current_round:
                                current_round.playerB_emotion = action.emotion
                                current_round.playerB_decision_scratchpad = action.scratchpad or ""
                                game_manager.session.add(current_round)
                                game_manager.session.commit()

        # Send wait message if game continues
        if not liars_manager.is_round_finished():
            await ws_conn_manager.send_personal_message(
                {"type": "wait", "content": "Processing..."},
                websocket,
            )
            await asyncio.sleep(0.5)  # Small delay for UI

    # Round finished - get results
    results = liars_manager.get_round_results()

    # Mark the round as completed in GameManager
    current_round = game_manager.current_round
    if current_round:
        current_round.playerA_strategy = StrategyEnum.COOPERATE  # Placeholder
        current_round.playerB_strategy = StrategyEnum.COOPERATE  # Placeholder
        current_round.playerA_payoff = results.get("total_dice_player_a", 0)
        current_round.playerB_payoff = results.get("total_dice_player_b", 0)
        game_manager.session.add(current_round)
        game_manager.session.commit()

    # Use LLM emotion if available, fallback to mock based on challenge result
    base_url = settings.FRONTEND_HOST.rstrip("/")
    current_round = game_manager.current_round
    bot_emotion = current_round.playerB_emotion if current_round and current_round.playerB_emotion else None
    if not bot_emotion or bot_emotion == "none":
        challenge_result = results.get("challenge_result", {})
        bot_player = "player_b" if is_player_a else "player_a"
        if challenge_result.get("winner") == bot_player:
            bot_emotion = "happiness"
        else:
            bot_emotion = random.choice(["sadness", "anger"])
    avatar_url = f"{base_url}/static/avatars/{game_manager.avatar_type.value}/{bot_emotion}.mp4"
    results["avatar_url"] = avatar_url
    results["playerB_emotion"] = bot_emotion

    # Add results to bot's history if using bot
    if use_bot:
        agent.add_results(results)

    # Send results to client
    await ws_conn_manager.send_personal_message(
        {
            "type": "results",
            "content": {
                "round_results": results,
                "game_history": [r.to_dict() for r in liars_manager.round_history],
            },
        },
        websocket,
    )


async def handle_ultimatum_turn(
    websocket: WebSocket,
    game_ws_id: str,
    game_manager: GameManager,
    agent: AgentServiceAbstract,
    use_bot: bool,
) -> None:
    """Handle a complete Ultimatum round with sequential turns (proposer then responder)."""
    ultimatum_manager = get_ultimatum_manager(game_ws_id)
    round_number = game_manager.get_current_round_number()

    # Start new round
    ultimatum_manager.start_new_round(round_number)

    # In Ultimatum: player_a is always proposer, player_b is always responder
    is_player_a = game_manager.get_user_session_position() == "player_a"
    is_human_proposer = is_player_a

    # Phase 1: Proposal
    if is_human_proposer:
        # Human is proposer - send move request
        state = ultimatum_manager.get_state_for_player(is_proposer=True)
        await ws_conn_manager.send_personal_message(
            {
                "type": "move",
                "content": {
                    "user_position": game_manager.get_user_session_position(),
                    "current_round_number": round_number,
                    "is_play_with_ai": use_bot,
                    "opponent_type": game_manager.opponent_type.value,
                    "need_imitate_human": game_manager.need_imitate_human,
                    # Ultimatum specific fields
                    "phase": "proposal",
                    "total_sum": ultimatum_manager.total_sum,
                    "is_proposer": True,
                    "proposer_keeps": None,
                    "responder_gets": None,
                },
            },
            websocket,
        )

        data = await websocket.receive_json()
        proposer_keeps = data.get("amount_to_keep", data.get("proposer_keeps", 0))
        emotion = data.get("emotion", "")

        ultimatum_manager.process_proposal(proposer_keeps)

        if emotion:
            game_manager.add_emotion_and_scratchpad(emotion, "")
    else:
        # Bot is proposer
        if use_bot:
            # Get LLM decision for proposal
            llm_state = ultimatum_manager.get_state_for_llm(is_proposer=True)
            history = ultimatum_manager.get_history_for_llm()

            game_state = GameState(
                round_number=round_number,
                player_position="player_a",
                is_player_a=True,
                game_specific_data=llm_state,
                available_actions=None,
            )

            # Create UltimatumService and get action
            ultimatum_service = UltimatumService()
            ultimatum_service.update_state_for_request(llm_state, history, is_proposer=True)
            agent.set_game_service(ultimatum_service)
            agent.init()

            action = await agent.make_sequential_move(game_state)

            if isinstance(action, UltimatumProposalAction):
                ultimatum_manager.process_proposal(action.amount_to_keep)
                logger.info(f"Bot proposed: keep {action.amount_to_keep}, give {action.amount_to_give}")

                # Store bot's emotion
                if action.emotion:
                    current_round = game_manager.current_round
                    if current_round:
                        current_round.playerA_emotion = action.emotion
                        current_round.playerA_decision_scratchpad = action.scratchpad or ""
                        game_manager.session.add(current_round)
                        game_manager.session.commit()

    # Send wait message between phases
    await ws_conn_manager.send_personal_message(
        {"type": "wait", "content": "Waiting for response..."},
        websocket,
    )
    await asyncio.sleep(0.5)

    # Phase 2: Response
    if not is_human_proposer:
        # Human is responder - send move request
        state = ultimatum_manager.get_state_for_player(is_proposer=False)
        await ws_conn_manager.send_personal_message(
            {
                "type": "move",
                "content": {
                    "user_position": game_manager.get_user_session_position(),
                    "current_round_number": round_number,
                    "is_play_with_ai": use_bot,
                    "opponent_type": game_manager.opponent_type.value,
                    "need_imitate_human": game_manager.need_imitate_human,
                    # Ultimatum specific fields
                    "phase": "response",
                    "total_sum": ultimatum_manager.total_sum,
                    "proposer_keeps": ultimatum_manager.current_round.proposer_keeps if ultimatum_manager.current_round else 0,
                    "responder_gets": ultimatum_manager.current_round.responder_gets if ultimatum_manager.current_round else 0,
                    "is_proposer": False,
                },
            },
            websocket,
        )

        data = await websocket.receive_json()
        accept = data.get("agree", data.get("accept", False))
        emotion = data.get("emotion", "")

        response = UltimatumResponseEnum.ACCEPT if accept else UltimatumResponseEnum.REJECT
        ultimatum_manager.process_response(response)

        if emotion:
            game_manager.add_emotion_and_scratchpad(emotion, "")
    else:
        # Bot is responder
        if use_bot:
            llm_state = ultimatum_manager.get_state_for_llm(is_proposer=False)
            history = ultimatum_manager.get_history_for_llm()

            game_state = GameState(
                round_number=round_number,
                player_position="player_b",
                is_player_a=False,
                game_specific_data=llm_state,
                available_actions=["accept", "reject"],
            )

            ultimatum_service = UltimatumService()
            ultimatum_service.update_state_for_request(llm_state, history, is_proposer=False)
            agent.set_game_service(ultimatum_service)
            agent.init()

            action = await agent.make_sequential_move(game_state)

            if isinstance(action, UltimatumResponseAction):
                ultimatum_manager.process_response(action.response)
                logger.info(f"Bot responded: {action.response.value}")

                # Store bot's emotion
                if action.emotion:
                    current_round = game_manager.current_round
                    if current_round:
                        current_round.playerB_emotion = action.emotion
                        current_round.playerB_decision_scratchpad = action.scratchpad or ""
                        game_manager.session.add(current_round)
                        game_manager.session.commit()

    # Round finished - get results
    round_result = ultimatum_manager.end_round()
    results = round_result["round_state"]

    # Map Ultimatum fields to common GameResultType for frontend
    results["playerA_payoff"] = results.get("proposer_payoff", 0)
    results["playerB_payoff"] = results.get("responder_payoff", 0)
    responder_strategy = "Accept" if results.get("response") == "accept" else "Reject"
    results["playerA_strategy"] = "Propose"
    results["playerB_strategy"] = responder_strategy
    results["round_number"] = results.get("round_number", round_number)
    results["total_score_proposer"] = round_result.get("total_score_proposer", 0)
    results["total_score_responder"] = round_result.get("total_score_responder", 0)

    # Mark the round as completed in GameManager
    current_round = game_manager.current_round
    if current_round:
        current_round.playerA_strategy = StrategyEnum.COOPERATE  # Placeholder
        current_round.playerB_strategy = StrategyEnum.COOPERATE  # Placeholder
        current_round.playerA_payoff = results.get("proposer_payoff", 0)
        current_round.playerB_payoff = results.get("responder_payoff", 0)
        game_manager.session.add(current_round)
        game_manager.session.commit()

    # Use LLM emotion if available, fallback to mock based on payoff
    # Bot can be proposer (playerA) or responder (playerB)
    base_url = settings.FRONTEND_HOST.rstrip("/")
    current_round = game_manager.current_round
    if is_human_proposer:
        # Bot is responder (playerB)
        bot_emotion = current_round.playerB_emotion if current_round and current_round.playerB_emotion else None
    else:
        # Bot is proposer (playerA)
        bot_emotion = current_round.playerA_emotion if current_round and current_round.playerA_emotion else None
    if not bot_emotion or bot_emotion == "none":
        bot_payoff = results.get("responder_payoff", 0) if is_human_proposer else results.get("proposer_payoff", 0)
        bot_emotion = "happiness" if bot_payoff > 0 else random.choice(["sadness", "anger"])
    avatar_url = f"{base_url}/static/avatars/{game_manager.avatar_type.value}/{bot_emotion}.mp4"
    results["avatar_url"] = avatar_url
    results["playerB_emotion"] = bot_emotion

    # Add results to bot's history if using bot
    if use_bot:
        agent.add_results(results)

    # Send results to client
    await ws_conn_manager.send_personal_message(
        {
            "type": "results",
            "content": {
                "round_results": results,
                "game_history": [r.to_dict() for r in ultimatum_manager.round_history],
            },
        },
        websocket,
    )


@router.get(
    "/debug-game",
    name="debug_game",
    dependencies=[Depends(UserAuthorizationService(["view games"]))],
    response_model=list[DebugPanelSchema],
)
def debug_game(
    game_repo: GameRepository = Depends(get_game_repository),
) -> Any:
    return game_repo.debug_game()


@router.get(
    "/debug-socket-connections",
    name="debug_socket_connections",
    dependencies=[Depends(UserAuthorizationService(["view games"]))],
    response_model=DebugSocketConnections,
)
def debug_sockets() -> Any:
    active_connections, logs_stdout = (
        ws_conn_manager.get_active_connections(),
        ws_conn_manager.get_logs_stdout(),
    )
    return {
        "active_connections": active_connections,
        "logs_stdout": logs_stdout,
    }
