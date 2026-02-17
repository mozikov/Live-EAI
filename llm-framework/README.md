# LLM Framework

Game theory framework for simulating games with LLM agents that support emotional prompting.

## Features

- **Multiple Games**: Prisoner's Dilemma, Ultimatum Game, Battle of Sexes, Public Goods Game
- **LLM Integration**: Support for OpenRouter API (GPT, Claude, etc.)
- **Emotional Prompting**: Configurable emotional states for agents
- **REST API**: FastAPI service for game action processing

## Installation

### Local Development

1. Install Poetry:
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   export PATH="$HOME/.local/bin:$PATH"
   ```

2. Clone the repository and navigate to the project folder.

3. Create a `.env` file:
   ```bash
   cp example.env .env
   ```

4. Add your API key:
   ```
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
   ```

5. Install dependencies and run:
   ```bash
   poetry install
   poetry run python main.py
   ```

### Docker (Standalone)

```bash
docker compose up -d
```

### Docker (With Web App)

See the root project README for running the complete stack.

## API Endpoints

- `GET /health` - Health check
- `POST /process_game_action` - Process a game turn with LLM agent

## Project Structure

```
llm-framework/
├── src/
│   ├── api.py           # FastAPI application
│   ├── config.py        # Configuration management
│   ├── llm_agent.py     # LLM agent implementation
│   ├── games/           # Game implementations
│   └── llm/             # LLM provider integrations
├── prompts/             # Prompt templates
│   ├── emotions/        # Emotional prompts
│   ├── games/           # Game-specific prompts
│   └── general/         # General prompts
├── config_examples/     # Example game configurations
└── logs/                # Game logs
```

## Logging

The project includes structured logging for monitoring game events:

- `GameLogger` abstraction with game-specific implementations
- `log_game_event` decorator for consistent event tracking
- JSON logs in the `logs/` directory
