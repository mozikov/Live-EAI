# LangFuse Deployment

Этот каталог содержит конфигурацию для развертывания LangFuse.

## Быстрый старт

1. Запустите LangFuse:
```bash
make langfuse-up
# или
cd langfuse
docker compose up -d
```

2. Подождите ~30-60 секунд, пока все сервисы запустятся и миграции применятся.

3. Откройте UI в браузере: http://localhost:3000

**✅ Все работает!**

Конфигурация использует стабильную версию образа `langfuse/langfuse:2.59.0`.

**Что работает:**
- ✅ UI доступен (http://localhost:3000)
- ✅ API endpoints работают
- ✅ Все миграции применены успешно
- ✅ Базы данных (PostgreSQL и ClickHouse) работают корректно
- ✅ Redis настроен и работает
- ✅ Инфраструктура полностью настроена

4. После создания аккаунта:
   - Создайте проект в UI
   - Получите API ключи (Public Key и Secret Key)
   - Добавьте их в `.env` файл `llm-framework/.env`:
     ```env
     LANGFUSE_ENABLED=true
     LANGFUSE_PUBLIC_KEY=your_public_key
     LANGFUSE_SECRET_KEY=your_secret_key
     LANGFUSE_HOST=http://langfuse_server:3000
     ```
   
   **Важно:** Используйте `http://langfuse_server:3000` (не `localhost`), так как LLM API работает в Docker и подключается через Docker network.

## Структура

- `docker-compose.yml` - конфигурация для развертывания LangFuse со всеми зависимостями (Postgres, ClickHouse, Redis)
- `README.md` - эта документация
- `TROUBLESHOOTING.md` - руководство по решению проблем
- `STATUS.md` - текущий статус компонентов

## Компоненты

Развертывание включает:
- **PostgreSQL** - основная база данных для метаданных
- **ClickHouse** - аналитическая база данных для трейсов и метрик (без кластера для простоты)
- **Redis** - кэш и очереди для фоновых задач
- **LangFuse Server** - основной сервис с UI и API (версия 2.59.0)

## Persistent Volumes

Данные сохраняются в Docker volumes:
- `langfuse_postgres_data` - данные PostgreSQL
- `langfuse_clickhouse_data` - данные ClickHouse

Для продакшена убедитесь, что эти volumes смонтированы на постоянное хранилище.

## Порты

- `3000` - LangFuse UI и API
- `5433` - PostgreSQL (внешний доступ для отладки)
- `8123` - ClickHouse HTTP API
- `9000` - ClickHouse Native Protocol
- `6379` - Redis (кэш и очереди)

## Остановка

```bash
docker-compose down
```

Для удаления данных:
```bash
docker-compose down -v
```


