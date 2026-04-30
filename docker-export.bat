@echo off
echo ============================================
echo    Samplika - Export for External Server
echo ============================================
echo.

echo Step 1: Stop current container...
call docker compose down

echo.
echo Step 2: Create backup of database...
call docker run --rm -v sample_registry_samplika_data:/data alpine tar czf /tmp/samplika_backup.tar.gz -C /data samplika.db

echo.
echo Step 3: Save Docker image...
call docker save samplika-api:latest -o samplika-image.tar

echo.
echo Step 4: Create deployment package...
if not exist "deploy_package" mkdir deploy_package
copy samplika-image.tar deploy_package\
copy docker-compose.yml deploy_package\

echo.
echo ============================================
echo Deployment package created: deploy_package\
echo.
echo To deploy on external server:
echo   1. Copy deploy_package folder to server
echo   2. Run: docker load -i samplika-image.tar
echo   3. Run: docker compose up -d
echo   4. Restore DB if needed:
echo      docker run --rm -v sample_registry_samplika_data:/data alpine tar xzf /tmp/samplika_backup.tar.gz -C /data
echo ============================================
echo.
pause
