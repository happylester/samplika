# Samplika - Система учёта контрольных образцов
## Промты и задачи проекта

### Основные требования
- Python 3.11+, FastAPI, SQLAlchemy, SQLite
- Тёмная тема с градиентным логотипом, меню навигации справа
- AI через OpenRouter API (модель: mistralai/mistral-large-2407)
- AI-функции: перераспределение, сроки хранения, протоколы, риск исчерпания

### Выполненные задачи

#### 1. База данных и модели
- Созданы модели: Product, Series, Sample, Withdrawal, Reminder, AuditLog
- Настроена SQLAlchemy с SQLite
- Добавлены данные: 10 продуктов, 30 серий, 16 образцов, 100 отборов

#### 2. API Endpoints
- /products/ - управление продуктами
- /series/ - управление сериями
- /samples/ - управление образцами
- /withdrawals/ - журнал отборов
- /withdrawals/statistics - статистика
- /withdrawals/reports - генерация отчётов
- /samples/expiring/soon - истекающие образцы
- /samples/low-quantity - мало остатка
- /withdrawals/trends - тренды отборов

#### 3. Отчёты (5 типов)
- inventory_summary - сводка по остаткам
- expiration_report - истечение срока (6 месяцев)
- withdrawal_history - история отборов
- audit_trail - аудиторская трасса
- consumption_forecast - прогноз расходов (AI)

#### 4. AI Помощник (OpenRouter + Mistral Large)
- /ai/redistribution - рекомендации по перераспределению
- /ai/shelf-life/discrepancies - выявление расхождений сроков
- /ai/protocol/generate - генерация протоколов отбора
- /ai/depletion-risk/{id} - оценка риска исчерпания
- /ai/depletion-risk/all - риск для всех образцов

#### 5. Веб-интерфейс
- Тёмная тема (Tailwind CSS)
- Градиентный логотип Samplika
- Меню навигации справа: Дашборд, Продукты, Серии, Образцы, Отчёты, AI Помощник
- Дашборд: статистика, график отборов, последние отборы, истекающие, мало остатка
- Таблицы: Продукты, Серии, Образцы с CRUD операциями
- Отчёты: 5 типов с таблицами и сводками
- AI Помощник: 4 функции с формами ввода

#### 6. Кодировка
- UTF-8 без BOM
- Русский текст отображается корректно
- Meta charset="UTF-8" в head

### Файлы проекта
```
C:\sample_registry\
├── app/
│   ├── __init__.py
│   ├── main_clean.py - основное приложение
│   ├── database.py - подключение к БД
│   ├── config.py - настройки (pydantic_settings)
│   ├── models/
│   │   ├── sample.py - модели SQLAlchemy
│   ├── routes/
│   │   ├── products.py
│   │   ├── series.py
│   │   ├── samples.py
│   │   ├── withdrawals.py
│   │   ├── reminders.py
│   │   └── ai.py - AI endpoints
│   ├── services/
│   │   ├── sample_service.py
│   │   ├── report_service.py - генерация отчётов
│   │   └── ai_service_openrouter.py - OpenRouter AI
│   └── schemas/
│       └── sample.py - Pydantic схемы
├── static/
│   ├── index.html - главный интерфейс
│   ├── ai.html - AI помощник
│   └── test.html
├── .env - настройки (AI_API_KEY, AI_MODEL)
├── Dockerfile
└── docker-compose.yml
```

### Docker конфигурация
```yaml
version: '3.8'
services:
  samplika_api:
    build: .
    ports:
      - "80:80"
    volumes:
      - ./data:/data
      - ./static:/app/static
    environment:
      - APP_NAME=Samplika
      - DATABASE_URL=sqlite:////data/samplika.db
      - AI_API_KEY=sk-or-v1-xxx
      - AI_MODEL=mistralai/mistral-large-2407
```

### Запуск
```bash
docker-compose up -d
```

### Доступ
- Веб-интерфейс: http://localhost
- API документация: http://localhost/docs
- AI помощник: http://localhost/ai

### Ключевые решения
- Использовать OpenRouter API вместо локальных AI модулей
- Синхронный httpx.Client вместо async для простоты
- Отключить SSL проверку для локальной разработки
- Загружать настройки через pydantic_settings
- UTF-8 кодировка без BOM для корректного отображения русского текста

### Проблемы и решения
1. **Кодировка UTF-16** → Конвертация в UTF-8 без BOM через PowerShell
2. **404 на OpenRouter API** → Смена модели на mistralai/mistral-large-2407
3. **403 Forbidden** → Географические ограничения (решено сменой модели)
4. **async/await ошибки** → Удаление async из всех методов AI сервиса
5. **Дублирование префикса /ai** → Удаление prefix из ai.py router
6. **Ошибки HTML в таблицах** → Исправление </div> на </td>
7. **Не работают вкладки** → Исправление showView функции
8. **Пустые отчёты** → Исправление генерации HTML таблиц
