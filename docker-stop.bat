@echo off
echo ============================================
echo    Samplika - Docker Stop
echo ============================================
echo.

cd /d C:\sample_registry

echo Stopping all services...
call docker compose down

echo.
echo ============================================
echo Samplika services stopped!
echo ============================================
echo.
echo To start again: docker-start.bat
echo.
pause
