import argparse

from app.infrastructure.depends import (
    get_game_config_emotion_factory,
    get_game_config_factory,
    get_game_factory,
    get_game_strategy_factory,
    get_translation_factory,
)

from .admin_seeder import admin_seeder
from .bots_seeder import bots_seeder
from .games_seeder import GamesSeeder
from .roles_seeder import roles_seeder
from .users_seeder import users_seeder

parser = argparse.ArgumentParser()
parser.add_argument("--seed", action="store_true")
args = parser.parse_args()

# initial data
roles_seeder()
admin_seeder()
bots_seeder()

games_seeder = GamesSeeder(
    game_factory=get_game_factory(),
    translation_factory=get_translation_factory(),
    game_strategy_factory=get_game_strategy_factory(),
    game_config_factory=get_game_config_factory(),
    game_config_emotion_factory=get_game_config_emotion_factory(),
)
games_seeder.seed()

# with fake data
if args.seed:
    users_seeder()
