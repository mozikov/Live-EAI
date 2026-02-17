import json

from src.abstract_factory import AbstractGameFactory
from src.config import RunConfig


def get_factory(game_name: str) -> AbstractGameFactory:
    if game_name == "ultimatum":
        from src.games.ultimatum.factory import UltimatumGameFactory

        return UltimatumGameFactory()
    elif game_name == "prisoners_dilemma":
        from src.games.prisoners_dilemma.factory import PrisonersDilemmaGameFactory

        return PrisonersDilemmaGameFactory()
    elif game_name == "public_goods":
        from src.games.public_goods.factory import PublicGoodsGameFactory

        return PublicGoodsGameFactory()
    elif game_name == "battle_of_sexes":
        from src.games.battle_of_sexes.factory import BattleOfSexesGameFactory

        return BattleOfSexesGameFactory()
    elif game_name == "kuhn_poker":
        from src.games.kuhn_poker.factory import KuhnPokerGameFactory

        return KuhnPokerGameFactory()
    elif game_name == "liars_dice":
        from src.games.liars_dice.factory import LiarsDiceGameFactory

        return LiarsDiceGameFactory()
    else:
        raise ValueError(f"Unknown game {game_name}")


def get_config_from_json(path: str) -> RunConfig:
    with open(path) as f:
        config = json.load(f)
    return RunConfig(**config)


def main(path: str):
    config = get_config_from_json(path)
    game_factory = get_factory(config.game_name)
    game = game_factory.get_game(config)
    game.run()
