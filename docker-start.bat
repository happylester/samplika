@echo off
echo ============================================
echo    Samplika - Docker Deployment
echo ============================================
echo.

REM Check if Docker is running
echo Checking Docker...
docker info >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop first.
    pause
    exit /b 1
)
echo OK: Docker is running
echo.

REM Check if docker-compose is available
echo Checking Docker Compose...
docker compose version >nul 2>&1
if errorlevel 1 (
    echo WARNING: docker compose not found, trying docker-compose...
    docker-compose --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Docker Compose is not installed!
        echo Please install Docker Desktop: https://www.docker.com/products/docker-desktop
        pause
        exit /b 1
    )
    set COMPOSE_CMD=docker-compose
) else (
    set COMPOSE_CMD=docker compose
)
echo OK: Docker Compose is available
echo.

cd /d C:\sample_registry

REM Build and start services
echo ============================================
echo Starting Samplika services...
echo ============================================
echo.
echo This will:
echo   1. Build the API container
echo   2. Start PostgreSQL database
echo   3. Start Redis cache
echo   4. Start Celery worker (optional)
echo   5. Start Celery beat scheduler (optional)
echo.
echo This may take a few minutes on first run.
echo.
set /p START="Start all services? (y/n): "
if /i not "%START%"=="y" exit /b 0

echo.
echo Starting services in detached mode...
call %COMPOSE_CMD% up -d --build

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start services!
    echo Check logs with: docker compose logs
    pause
    exit /b 1
)

echo.
echo ============================================
echo SUCCESS! Samplika is running!
echo ============================================
echo.
echo Services:
echo   API:      http://localhost:8000
echo   Swagger:  http://localhost:8000/docs
echo   DB:       localhost:5432
echo   Redis:    localhost:6379
echo.
echo Commands:
echo   View logs:     docker compose logs -f
echo   Stop:          docker compose down
echo   Restart:       docker compose restart
echo   View status:   docker compose ps
echo.
echo To seed initial data:
echo   docker compose exec api python seed_data.py
echo.

REM Wait for API to be ready
echo Waiting for API to be ready...
for /L %%i in (1,1,30) do (
    timeout /t 2 /nobreak >nul
    curl -s http://localhost:8000/health >nul 2>&1
    if errorlevel 1 (
        echo Still starting... (%%i/30)
    ) else (
        echo API is ready!
        goto :ready
    )
)

:ready
echo.
echo Open your browser: http://localhost:8000
echo.
pause
