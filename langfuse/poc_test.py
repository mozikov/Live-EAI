#!/usr/bin/env python3
"""
PoC скрипт для тестирования интеграции LangFuse с LLM.

Этот скрипт демонстрирует базовую интеграцию LangFuse для трейсинга LLM-запросов.
"""

import os
import sys
from datetime import datetime

# Добавляем путь к llm-framework для импорта
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "llm-framework"))

from langfuse import Langfuse
from langfuse.callback import CallbackHandler
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# Настройки LangFuse (должны быть в переменных окружения)
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY", "pk-lf-...")
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY", "sk-lf-...")
LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "http://localhost:3000")

# Настройки OpenAI (для теста)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")


def test_llm_call_with_langfuse(
    prompt: str,
    session_id: str,
    user_id: str,
    game_name: str,
    langfuse_client: Langfuse,
) -> str:
    """
    Тестовая функция для вызова LLM с трейсингом через LangFuse.

    Args:
        prompt: Текст промпта
        session_id: ID игровой сессии
        user_id: ID пользователя
        game_name: Название игры
        langfuse_client: LangFuse клиент

    Returns:
        Ответ от LLM
    """
    # Создаем CallbackHandler для трейсинга
    callback_handler = CallbackHandler(
        public_key=LANGFUSE_PUBLIC_KEY,
        secret_key=LANGFUSE_SECRET_KEY,
        host=LANGFUSE_HOST,
        session_id=session_id,
        user_id=user_id,
        metadata={
            "game_name": game_name,
            "timestamp": datetime.now().isoformat(),
        },
    )

    # Создаем LLM модель
    model = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
    )

    # Вызываем LLM с callback для трейсинга
    messages = [HumanMessage(content=prompt)]
    response = model.invoke(messages, config={"callbacks": [callback_handler]})

    return response.content


def main():
    """Основная функция для запуска PoC теста."""
    print("=" * 60)
    print("LangFuse PoC Test")
    print("=" * 60)

    # Проверяем наличие необходимых переменных окружения
    if not LANGFUSE_PUBLIC_KEY or LANGFUSE_PUBLIC_KEY == "pk-lf-...":
        print("ERROR: LANGFUSE_PUBLIC_KEY не установлен")
        print("Установите переменные окружения:")
        print("  export LANGFUSE_PUBLIC_KEY='your_public_key'")
        print("  export LANGFUSE_SECRET_KEY='your_secret_key'")
        print("  export LANGFUSE_HOST='http://localhost:3000'")
        sys.exit(1)

    if not OPENAI_API_KEY:
        print("ERROR: OPENAI_API_KEY не установлен")
        sys.exit(1)

    # Инициализируем LangFuse клиент
    langfuse = Langfuse(
        public_key=LANGFUSE_PUBLIC_KEY,
        secret_key=LANGFUSE_SECRET_KEY,
        host=LANGFUSE_HOST,
    )

    print(f"\nLangFuse инициализирован: {LANGFUSE_HOST}")

    # Тестовые данные
    test_session_id = "test_session_123"
    test_user_id = "test_user_456"
    test_game_name = "prisoners_dilemma"
    test_prompt = "You are playing a game. What is your strategy?"

    print(f"\nТестовые параметры:")
    print(f"  Session ID: {test_session_id}")
    print(f"  User ID: {test_user_id}")
    print(f"  Game: {test_game_name}")
    print(f"  Prompt: {test_prompt}")

    try:
        # Выполняем тестовый вызов
        print("\nВыполняю LLM запрос...")
        response = test_llm_call_with_langfuse(
            prompt=test_prompt,
            session_id=test_session_id,
            user_id=test_user_id,
            game_name=test_game_name,
            langfuse_client=langfuse,
        )

        print(f"\nОтвет от LLM:")
        print(f"  {response}")

        # Отправляем все данные в LangFuse
        langfuse.flush()

        print("\n" + "=" * 60)
        print("✅ PoC тест завершен успешно!")
        print("=" * 60)
        print(f"\nПроверьте результаты в LangFuse UI: {LANGFUSE_HOST}")
        print(f"Ищите трейс с session_id: {test_session_id}")

    except Exception as e:
        print(f"\n❌ Ошибка при выполнении теста: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

