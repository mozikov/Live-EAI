import argparse

from app.infrastructure.db import drop_all_tables
from app.infrastructure.redis_client import get_redis


def clear_redis() -> None:
    with get_redis() as redis_client:
        redis_client.flushdb()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--y", action="store_true")
    args = parser.parse_args()

    if args.y:
        answer = "y"
    else:
        answer = input("Drop all tables. Are you sure? (y/n)")

    if answer.lower() in ["y", "yes"]:
        drop_all_tables()
        clear_redis()
