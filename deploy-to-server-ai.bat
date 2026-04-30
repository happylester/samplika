@echo off
echo ============================================
echo    Samplika - Deploy to Server
echo ============================================
echo.

echo Building latest image with AI features...
docker build -t samplika-api-with-data:latest .

echo.
echo Saving image to file...
docker save samplika-api-with-data:latest -o samplika-latest.tar

echo.
echo Creating deploy package...
if not exist "deploy_server" mkdir deploy_server
copy samplika-latest.tar deploy_server\
copy docker-compose.yml deploy_server\

echo.
echo ============================================
echo DEPLOY PACKAGE READY!
echo ============================================
echo.
echo Location: C:\sample_registry\deploy_server\
echo   - samplika-latest.tar (latest image with AI)
echo   - docker-compose.yml
echo.
echo Instructions:
echo   1. Copy deploy_server folder to server
echo   2. SSH to server: ssh root@89.127.210.79
echo   3. Run:
echo      cd /opt/samplika
echo      docker load -i samplika-latest.tar
echo      docker stop samplika_api
echo      docker rm samplika_api
echo      docker run -d --name samplika_api -p 80:80 -v samplika_data:/data samplika-api-with-data:latest
echo      docker logs samplika_api
echo.
echo   4. Test: curl http://localhost/ai/depletion-risk/all
echo   5. Open: http://samplika.ru/ai
echo ============================================
echo.
pause
