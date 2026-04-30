from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import settings
from app.database import engine, Base
from app.routes import samples_simple as samples, withdrawals, reminders, products, series, ai

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="""
## Система учёта контрольных образцов

Основные возможности:
- **Управление продуктами**: Каталог лекарственных средств и контрольных стандартов
- **Учёт серий**: Регистрация партий с датами выпуска и сроками хранения
- **Контрольные образцы**: Детальный учёт образцов с условиями хранения
- **Журнал отборов**: Полная история отборов для анализов
- **AI-напоминания**: Умные уведомления о плановых отборах и истечении срока
- **Прогнозирование**: AI-прогноз расхода материалов
- **Отчёты**: Сводки для инспекций и аудитов
    """,
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(products.router)
app.include_router(series.router)
app.include_router(samples.router)
app.include_router(withdrawals.router)
app.include_router(reminders.router)
app.include_router(ai.router)

# Mount static files
import os
from pathlib import Path

# Get the project root directory (parent of app directory)
project_root = Path(__file__).parent.parent
static_dir = project_root / "static"

print(f"Project root: {project_root}")
print(f"Static dir: {static_dir}")
print(f"Static exists: {static_dir.exists()}")
print(f"index.html exists: {(static_dir / 'index.html').exists()}")

if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

@app.get("/")
def read_root():
    index_file = static_dir / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return {"message": "Web interface not found", "api_docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
