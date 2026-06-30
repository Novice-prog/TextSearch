# Document Search Service

Простой поисковик по текстам документов с использованием FastAPI, PostgreSQL и Elasticsearch.

## Особенности

- ✅ Полнотекстовый поиск по документам через Elasticsearch
- ✅ Сохранение данных в PostgreSQL
- ✅ Асинхронные операции для лучшей производительности
- ✅ REST API с автоматической документацией (Swagger/ReDoc)
- ✅ Полное покрытие функциональными тестами
- ✅ Работает в Docker с docker-compose
- ✅ Поддержка SQLite для разработки, PostgreSQL для production

## Требования

- Python 3.12+
- Docker и Docker Compose (для запуска в контейнерах)
- PostgreSQL 16 и Elasticsearch 8.15.0 (если запускать без Docker)

## Быстрый старт

### Вариант 1: Docker Compose (рекомендуется)

Одна команда поднимает всё: PostgreSQL, Elasticsearch и сам сервис.

```bash
docker compose up --build
```

- Сервис: http://localhost:8000
- Документация (Swagger): http://localhost:8000/docs

**Данные загружаются автоматически.** При первом запуске, если база пустая,
приложение само читает `posts.csv` и заполняет PostgreSQL и индекс Elasticsearch
(1500 документов). Никаких дополнительных команд запускать не нужно.

Данные сохраняются в Docker-томах (`pgdata`, `esdata`), поэтому при повторном
`docker compose up` повторная загрузка пропускается. Чтобы начать с чистого
листа (и перезагрузить данные), выполните:

```bash
docker compose down -v && docker compose up --build
```

### Вариант 2: Локальная разработка

```bash
# 1. Создаем виртуальное окружение
python -m venv .venv

# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 2. Устанавливаем зависимости
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 3. Запускаем сервис
uvicorn app.main:app --reload
```

Сервис будет доступен на `http://localhost:8000`

**Примечание:** При разработке используется SQLite для упрощения настройки.
Elasticsearch всё равно требуется для работы поиска (например, через
`docker run -p 9200:9200 -e discovery.type=single-node -e xpack.security.enabled=false docker.elastic.co/elasticsearch/elasticsearch:8.15.0`).

Данные можно также загрузить вручную в любой момент:

```bash
python -m app.scripts.load_data posts.csv
```



## Конфигурация

Переменные окружения в файле `.env`:

| Переменная | По умолчанию | Описание |
|-----------|---------|----------|
| `DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/documents` | URL подключения к БД. Поддерживает SQLite и PostgreSQL |
| `ELASTIC_URL` | `http://localhost:9200` | URL Elasticsearch |
| `ELASTIC_INDEX` | `documents` | Название индекса Elasticsearch |
| `SEARCH_SIZE` | `20` | Максимум результатов в одном запросе поиска |


## API Endpoints

### Поиск документов

```
GET /search?q=<query>
```

**Параметры:**
- `q` (строка, обязательно): текстовый поисковый запрос (минимум 1 символ)

**Ответ (200 OK):**
```json
[
  {
    "id": "1",
    "text": "текст документа для поиска",
    "rubrics": ["рубрика1", "рубрика2"],
    "created_date": "2023-05-01T10:00:00"
  }
]
```

**Примеры:**
```bash
# Поиск по ключевому слову
curl "http://localhost:8000/search?q=python"

# Поиск фразы
curl "http://localhost:8000/search?q=машинное обучение"
```

Возвращает первые 20 документов, упорядоченные по дате создания (новые в начале).

### Удаление документа

```
DELETE /documents/{id}
```

**Параметры:**
- `id` (строка, обязательно): ID документа

**Ответ (204 No Content):** документ успешно удален

**Ответ (404 Not Found):** документ не найден

**Примеры:**
```bash
# Удалить документ с ID "123"
curl -X DELETE "http://localhost:8000/documents/123"
```

Удаляет документ из БД и поискового индекса Elasticsearch одновременно.

## API Документация

Интерактивная документация доступна по адресам:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

Статическая документация: [docs.json](docs.json)

## Тестирование

```bash
# Запуск всех тестов
pytest
```

Тесты включают:
- Поиск документов по запросу
- Проверку обязательности параметра query
- Обработку пустого результата
- Удаление существующего документа
- Обработку удаления несуществующего документа

## Загрузка данных

Скрипт `load_data.py` загружает данные из CSV файла в PostgreSQL и Elasticsearch:

```bash
python -m app.scripts.load_data <path_to_csv>
```

Формат CSV:
```
id,rubrics,text,created_date
1,"['rubric1', 'rubric2']","документ текст","2023-05-01 10:00:00"
```

Скрипт:
- Парсит рубрики (поддерживает форматы: Python список или CSV)
- Парсит даты в формате `YYYY-MM-DD HH:MM:SS`
- Загружает данные батчами по 500 записей
- Пропускает дубликаты (конфликты по primary key)

## Структура проекта

```
.
├── app/
│   ├── api/
│   │   ├── routes.py      # API endpoints
│   │   └── schemas.py     # Pydantic схемы
│   ├── db/
│   │   ├── database.py    # SQLAlchemy конфигурация
│   │   └── models.py      # ORM модели
│   ├── services/
│   │   ├── elastic.py     # Elasticsearch интеграция
│   │   ├── repository.py  # БД операции
│   │   └── search_service.py # Бизнес-логика поиска
│   ├── scripts/
│   │   └── load_data.py   # Загрузка CSV в БД и индекс
│   ├── config.py          # Конфигурация приложения
│   ├── main.py            # FastAPI приложение
│   └── __init__.py
├── tests/
│   ├── conftest.py        # Pytest fixtures
│   └── test_api.py        # Тесты API
├── docker-compose.yml     # Docker Compose конфигурация
├── Dockerfile             # Docker образ для приложения
├── requirements.txt       # Зависимости
├── requirements-dev.txt   # Зависимости для разработки
├── pytest.ini             # Pytest конфигурация
├── README.md              # Этот файл
├── docs.json              # OpenAPI документация
└── posts.csv              # Тестовые данные
```

## Особенности

- **Асинхронные операции**: все операции БД и Elasticsearch выполняются асинхронно
- **Поиск по полнотекстовому индексу**: использует Elasticsearch для быстрого поиска
- **Работает в Docker**: включены Dockerfile и docker-compose.yml
- **Покрытие тестами**: функциональные тесты для основных операций
- **OpenAPI документация**: автоматически генерируется FastAPI


