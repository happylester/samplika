@echo off
echo ============================================
echo    Samplika - Docker Logs
echo ============================================
echo.

cd /d C:\sample_registry

echo Choosing service to view logs...
echo.
echo 1. All services
echo 2. API only
echo 3. Database only
echo 4. Worker only
echo 5. Beat only
echo 6. Redis only
echo.
set /p SERVICE="Choose service (1-6): "

if "%SERVICE%"=="1" (
    call docker compose logs -f
) else if "%SERVICE%"=="2" (
    call docker compose logs -f api
) else if "%SERVICE%"=="3" (
    call docker compose logs -f db
) else if "%SERVICE%"=="4" (
    call docker compose logs -f worker
) else if "%SERVICE%"=="5" (
    call docker compose logs -f beat
) else if "%SERVICE%"=="6" (
    call docker compose logs -f redis
) else (
    echo Invalid option!
    pause
    exit /b 1
)
