@echo off
echo ============================================
echo    Samplika - Full Export with Data
echo ============================================
echo.

echo Step 1: Stop container...
call docker compose down

echo.
echo Step 2: Commit container with data to image...
call docker commit samplika_api samplika-api-with-data:latest

echo.
echo Step 3: Save complete image to file...
call docker save samplika-api-with-data:latest -o samplika-full-export.tar

echo.
echo Step 4: Prepare deployment files...
if not exist "deploy_package" mkdir deploy_package
copy docker-compose.yml deploy_package\
copy samplika-full-export.tar deploy_package\

echo.
echo ============================================
echo SUCCESS! Full export created!
echo.
echo Location: C:\sample_registry\deploy_package\
echo   - samplika-full-export.tar (image + data)
echo   - docker-compose.yml
echo.
echo To deploy on external server:
echo   1. Copy deploy_package folder to server
echo   2. Run: docker load -i samplika-full-export.tar
echo   3. Run: docker compose up -d
echo   4. Open: http://localhost
echo ============================================
echo.
pause
