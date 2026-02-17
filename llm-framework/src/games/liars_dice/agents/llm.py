from pydantic import BaseModel, Field

from src.games.liars_dice import (
    BidAction,
    ChallengeAction,
    LiarsDiceAgent,
    LiarsDiceGameState,
)
from src.llm.prompts import GamePromptComponent, PromptComponent, EmotionPromptComponent, Prompt
from src.llm_agent import LLMAgent


class PlayerAction(BaseModel):
    """Combined action class that can represent either a bid or a challenge."""
    action_type: str = Field(..., description="Either 'bid' or 'challenge'")
    quantity: int | None = Field(None, description="Required if action_type is 'bid'")
    face_value: int | None = Field(None, description="Required if action_type is 'bid'")
    challenge: bool | None = Field(None, description="Required if action_type is 'challenge'")


class LiarsDiceLLMAgent(LLMAgent, LiarsDiceAgent):
    game_name: str = "liars_dice"

    check_emotion_after_round: bool = True
    check_emotion_after_player_turn: bool = False

    @property
    def action_class(self) -> type[PlayerAction]:
        return PlayerAction

    def make_step(self, state: LiarsDiceGameState) -> BidAction | ChallengeAction:
        # Override make_step to convert PlayerAction to BidAction or ChallengeAction
        prompt_components = self._get_generate_action_setup(state)
        emotion_component = EmotionPromptComponent(emotion=self.emotion)
        prompt_components.append(emotion_component)
        final_component = self._get_generate_action_prompt_component(state)
        prompt_components.append(final_component)
        prompt = Prompt(prompt_components=prompt_components, output_class=self.action_class)
        response: PlayerAction = self.prompt_runner.run_prompt(prompt)
        prompt_string = prompt.to_string()
        self.game_logger.log_llm_call(prompt_string, self.prompt_runner.model_name)
        
        # Convert PlayerAction to BidAction or ChallengeAction
        if response.action_type == "bid":
            if response.quantity is None or response.face_value is None:
                raise ValueError("Bid action requires quantity and face_value")
            return BidAction(quantity=response.quantity, face_value=response.face_value)
        elif response.action_type == "challenge":
            return ChallengeAction(challenge=True)
        else:
            raise ValueError(f"Unknown action_type: {response.action_type}")

    def __get_game_setup_prompt_components(
        self, state: LiarsDiceGameState
    ) -> list[PromptComponent]:
        # Get player's own dice - limit to actual dice count
        player_dice_list = state.current_round_state.player_dice.get(self.player, [])
        player_dice_count = state.current_round_state.player_dice_count.get(self.player, 0)
        # Only show the actual number of dice the player has
        player_dice = player_dice_list[:player_dice_count] if player_dice_count > 0 else []
        player_dice_str = ", ".join(str(die) for die in player_dice)

        setup: list[PromptComponent] = [
            GamePromptComponent(
                game_name=self.game_name,
                component_name="intro",
                params={"coplayer": self.configs.keywords.get("coplayer", "opponent")},
            ),
            GamePromptComponent(
                game_name=self.game_name,
                component_name="rules",
                params={
                    "coplayer": self.configs.keywords.get("coplayer", "opponent"),
                    "n_dice": str(player_dice_count),
                    "wild_face_value": str(state.game_config.wild_face_value),
                },
            ),
        ]

        # Add round history with full details
        for round_idx, past_round_state in enumerate(state.history):
            round_num = round_idx + 1
            history_parts = []
            
            # Collect all bids and challenges from actions
            bids = []
            challenges = []
            
            # Process actions to extract bids and challenges
            for player, action in past_round_state.actions.items():
                if isinstance(action, BidAction):
                    bids.append((player.name, action.quantity, action.face_value))
                elif isinstance(action, ChallengeAction) and action.challenge:
                    challenges.append(player.name)
            
            # Add bids information (from actions and current_bid)
            bid_strs = []
            for bidder_name, quantity, face_value in bids:
                bid_strs.append(f"{bidder_name} bid {quantity} dice showing {face_value}")
            
            # Also include the final bid if it's different from actions
            if past_round_state.current_bid is not None:
                quantity, face_value = past_round_state.current_bid
                bidder_name = (
                    past_round_state.bidder.name if past_round_state.bidder else "Unknown"
                )
                final_bid_str = f"{bidder_name} bid {quantity} dice showing {face_value}"
                if final_bid_str not in bid_strs:
                    bid_strs.append(final_bid_str)
            
            if bid_strs:
                history_parts.append(f"Bids: {', '.join(bid_strs)}")
            
            # Add challenges information with results
            if past_round_state.challenge_result is not None:
                result = past_round_state.challenge_result
                actual_count = result.get("actual_count", 0)
                bid_quantity = result.get("bid_quantity", 0)
                bid_face_value = result.get("bid_face_value", 0)
                winner = result.get("winner", "Unknown")
                loser = result.get("loser", "Unknown")
                
                challenger_name = past_round_state.challenger.name if past_round_state.challenger else "Unknown"
                bidder_name = past_round_state.bidder.name if past_round_state.bidder else "Unknown"
                
                history_parts.append(
                    f"Challenge: {challenger_name} challenged {bidder_name}'s bid of {bid_quantity} dice showing {bid_face_value}. "
                    f"Actual count was {actual_count}. {winner} won, {loser} lost a die."
                )
            
            # Determine round winner based on final dice counts
            if past_round_state.player_dice_count:
                players_with_dice = [
                    (player.name, count) 
                    for player, count in past_round_state.player_dice_count.items() 
                    if count > 0
                ]
                players_without_dice = [
                    (player.name, count) 
                    for player, count in past_round_state.player_dice_count.items() 
                    if count == 0
                ]
                
                if len(players_with_dice) == 1:
                    winner_name, winner_dice = players_with_dice[0]
                    history_parts.append(
                        f"Round winner: {winner_name} (with {winner_dice} dice remaining)"
                    )
                elif len(players_without_dice) == 1:
                    loser_name, _ = players_without_dice[0]
                    remaining_players = [name for name, _ in players_with_dice]
                    if remaining_players:
                        history_parts.append(
                            f"Round winner: {', '.join(remaining_players)} (loser: {loser_name} with 0 dice)"
                        )
            
            # Combine all history parts for this round
            if history_parts:
                full_history = f"Round {round_num}: {' | '.join(history_parts)}"
                history_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="round_history",
                    params={"history": full_history},
                )
                setup.append(history_component)

        return setup

    def _get_generate_action_setup(self, state: LiarsDiceGameState) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        return setup_components

    def _get_generate_action_prompt_component(
        self, state: LiarsDiceGameState
    ) -> PromptComponent:
        # Get player's own dice - limit to actual dice count
        player_dice_list = state.current_round_state.player_dice.get(self.player, [])
        player_dice_count = state.current_round_state.player_dice_count.get(self.player, 0)
        # Only show the actual number of dice the player has
        player_dice = player_dice_list[:player_dice_count] if player_dice_count > 0 else []
        player_dice_str = ", ".join(str(die) for die in player_dice)
        
        params = {
            "player_dice": player_dice_str,
            "coplayer": self.configs.keywords.get("coplayer", "opponent"),
            "wild_face_value": str(state.game_config.wild_face_value),
        }
        
        if state.current_round_state.current_bid is not None:
            quantity, face_value = state.current_round_state.current_bid
            bidder_name = (
                state.current_round_state.bidder.name
                if state.current_round_state.bidder
                else "Unknown"
            )
            params["current_bid"] = f"Current bid: {bidder_name} bid {quantity} dice showing {face_value}"
            params["has_bid"] = "true"
        else:
            params["current_bid"] = "No current bid."
            params["has_bid"] = "false"
        
        return GamePromptComponent(
            game_name=self.game_name,
            component_name="action",
            params=params,
        )

    def _get_generate_inner_emotion_setup(
        self, state: LiarsDiceGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        # Add post-action component
        if self.player in state.current_round_state.actions:
            action = state.current_round_state.actions[self.player]
            if isinstance(action, BidAction):
                post_action_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="post_bid",
                    params={
                        "quantity": str(action.quantity),
                        "face_value": str(action.face_value),
                    },
                )
            elif isinstance(action, ChallengeAction):
                post_action_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="post_challenge",
                    params={},
                )
            else:
                post_action_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="post_action",
                    params={},
                )
            setup_components.append(post_action_component)
        return setup_components

    def _get_generate_outer_emotion_setup(
        self, state: LiarsDiceGameState
    ) -> list[PromptComponent]:
        setup_components = self.__get_game_setup_prompt_components(state)
        # Add post-action component
        if self.player in state.current_round_state.actions:
            action = state.current_round_state.actions[self.player]
            if isinstance(action, BidAction):
                post_action_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="post_bid",
                    params={
                        "quantity": str(action.quantity),
                        "face_value": str(action.face_value),
                    },
                )
            elif isinstance(action, ChallengeAction):
                post_action_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="post_challenge",
                    params={},
                )
            else:
                post_action_component = GamePromptComponent(
                    game_name=self.game_name,
                    component_name="post_action",
                    params={},
                )
            setup_components.append(post_action_component)
        return setup_components

