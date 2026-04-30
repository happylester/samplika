# Sample Registry - Система учёта контрольных образцов

Система для учёта контрольных образцов регистрационных и стабилизационных серий с AI-напоминаниями, прогнозированием расхода и полной аудиторской трассой.

## Основные возможности

### 1. Управление продуктами и сериями
- **Карточка серии**: продукт, партия, дата выпуска, срок хранения
- **Классификация**: лекарственные средства, биологические, контрольные стандарты, химические
- **Регистрационные данные**: номера регистрации, производитель

### 2. Контрольные образцы
- **Детальная информация**: количество единиц, тип контейнера, идентификатор контейнера
- **Места хранения**: склад, зона, конкретное расположение
- **Условия хранения**: 
  - Температура (мин/макс)
  - Влажность (низкая/нормальная/высокая/контролируемая)
  - Световой режим (темнота/косвенный/рассеянный/контролируемый)
- **Мониторинг условий**: журнал записей температуры, влажности, отклонений

### 3. Журнал отборов
- **Цели отборов**: проверка стабильности, контроль качества, сертификация, аудит, исследования
- **Детали анализа**: тип анализа, номер анализа, лаборатория
- **Персонал**: инициатор, утверждающий, исполнитель
- **Результаты**: статус результата, комментарии

### 4. Учёт остатков
- **Автоматический пересчёт** после каждого отбора
- **Статусы**: активный, исчерпан, истёк, в тестировании, зарезервирован
- **Алерты**: уведомления о низком остатке (<20%)

### 5. AI-функции
- **Прогноз расхода**: когда закончится материал при текущем графике отборов
- **Умные напоминания**: 
  - Об истечении срока хранения
  - О плановых проверках стабильности
  - О низком остатке
- **Анализ тенденций**: прогноз на основе истории отборов

### 6. Отчёты
- **Сводка по остаткам**: текущие остатки по всем сериям
- **Отчёт об истечении срока**: образцы, истекающие в заданный период
- **История отборов**: полная история по серии/продукту/периоду
- **Аудитная трасса**: все изменения в системе
- **Прогноз расходов**: когда закончится материал

## Стек технологий

- **Backend**: Python 3.11+, FastAPI
- **Database**: PostgreSQL 14+
- **Task Queue**: Celery + Redis
- **AI**: Интеграция с LLM для генерации умных уведомлений
- **ORM**: SQLAlchemy 2.0
- **Validation**: Pydantic V2

## Быстрый старт

### Требования

- Python 3.11+
- PostgreSQL 14+
- Redis 7+

### Установка

1. Клонируйте репозиторий:
```bash
git clone <repository-url>
cd sample_registry
```

2. Создайте виртуальное окружение:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

3. Установите зависимости:
```bash
pip install -r requirements.txt
```

4. Настройте переменные окружения:
```bash
cp .env.example .env
# Отредактируйте .env с вашими настройками
```

5. Инициализируйте базу данных:
```bash
python seed_data.py
```

6. Запустите приложение:
```bash
# Terminal 1: Main API
uvicorn app.main:app --reload

# Terminal 2: Celery Worker (optional)
celery -A app.tasks worker --loglevel=info

# Terminal 3: Celery Beat (optional)
celery -A app.tasks beat --loglevel=info
```

## API Endpoints

### Products
- `GET /products/` - Получить список продуктов
- `GET /products/{id}` - Информация о продукте
- `POST /products/` - Создать продукт
- `PUT /products/{id}` - Обновить продукт
- `GET /products/{id}/series` - Серии продукта
- `GET /products/{id}/samples` - Образцы продукта
- `GET /products/{id}/forecasts` - Прогнозы по продукту

### Series
- `GET /series/` - Получить список серий
- `GET /series/{id}` - Информация о серии
- `POST /series/` - Создать серию
- `PUT /series/{id}` - Обновить серию
- `GET /series/{id}/samples` - Образцы серии
- `POST /series/{id}/samples` - Создать образец

### Samples
- `GET /samples/` - Получить список образцов
- `GET /samples/{id}` - Информация об образце
- `PUT /samples/{id}` - Обновить образец
- `GET /samples/{id}/storage-history` - История хранения
- `POST /samples/{id}/monitoring` - Запись мониторинга условий

### Withdrawals
- `POST /withdrawals/` - Создать отбор
- `GET /withdrawals/sample/{sample_id}` - Отборы образца
- `GET /withdrawals/series/{series_id}` - Отборы серии
- `GET /withdrawals/statistics` - Статистика отборов

### Reports
- `GET /reports` - Список отчётов
- `POST /reports` - Сгенерировать отчёт
- `GET /reports/{id}` - Получить отчёт

### Reminders
- `GET /reminders/pending` - Ожидающие напоминания
- `POST /reminders/` - Создать напоминание
- `POST /reminders/{id}/sent` - Отметить как отправленное

## Структура проекта

```
sample_registry/
├── app/
│   ├── models/
│   │   ├── sample.py      # Продукты, серии, образцы, отборы
│   │   └── report.py      # Отчёты и прогнозы
│   ├── schemas/
│   │   └── sample.py      # Pydantic схемы
│   ├── routes/
│   │   ├── products.py    # API продуктов
│   │   ├── series.py      # API серий и образцов
│   │   ├── withdrawals.py # API отборов и отчётов
│   │   └── reminders.py   # API напоминаний
│   ├── services/
│   │   ├── sample_service.py  # Бизнес-логика
│   │   ├── report_service.py  # Генерация отчётов
│   │   └── ai_service.py      # AI-функции
│   ├── utils/
│   │   └── seed_data.py   # Генератор тестовых данных
│   ├── config.py          # Конфигурация
│   ├── database.py        # DB подключения
│   └── main.py            # FastAPI приложение
├── tests/                 # Тесты
├── docker-compose.yml     # Docker конфигурация
├── requirements.txt       # Зависимости
└── README.md              # Документация
```

## Генерация тестовых данных

Система автоматически генерирует:
- 50 контрольных образцов с разными условиями хранения
- 100 записей об отборах
- Напоминания об истекающих сроках и плановых проверках

```bash
python seed_data.py
```

## API Примеры

### Создать продукт
```bash
curl -X POST "http://localhost:8000/products/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Антибиотик Амоксициллин",
    "product_type": "pharmaceutical",
    "code": "AMX-001",
    "manufacturer": "ФармКомпания А"
  }'
```

### Создать серию
```bash
curl -X POST "http://localhost:8000/series/" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "batch_number": "BATCH-2024-001",
    "release_date": "2024-01-15",
    "shelf_life_months": 24,
    "registry_number": "SR-2024-0001"
  }'
```

### Создать образец
```bash
curl -X POST "http://localhost:8000/series/1/samples" \
  -H "Content-Type: application/json" \
  -d '{
    "sample_number": "SMPL-00001",
    "container_type": "Стеклянный флакон",
    "initial_quantity": 500,
    "storage_condition": "refrigerated",
    "humidity": "controlled",
    "light_condition": "dark",
    "storage_location": "Холодильник Б-1",
    "storage_zone": "Зона 3"
  }'
```

### Создать отбор
```bash
curl -X POST "http://localhost:8000/withdrawals/" \
  -H "Content-Type: application/json" \
  -d '{
    "sample_id": 1,
    "quantity": 10,
    "purpose": "stability_test",
    "purpose_description": "Плановая проверка стабильности",
    "analysis_type": "Химический анализ",
    "lab_name": "Лаборатория №1"
  }'
```

### Получить статистику
```bash
curl "http://localhost:8000/withdrawals/statistics"
```

### Сгенерировать отчёт
```bash
curl -X POST "http://localhost:8000/withdrawals/reports" \
  -H "Content-Type: application/json" \
  -d '{
    "report_type": "inventory_summary",
    "period_start": "2024-01-01",
    "period_end": "2024-12-31"
  }'
```

### Создать прогноз расхода
```bash
curl -X POST "http://localhost:8000/products/1/forecasts" \
  -H "Content-Type: application/json" \
  -d '{
    "sample_id": 1,
    "forecast_period_months": 12
  }'
```

## Документация API

После запуска приложения доступна Swagger документация:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Лицензия

MIT License
