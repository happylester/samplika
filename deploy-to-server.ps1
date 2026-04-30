# Samplika - Full Deployment Script
# Перенос контейнера на внешний сервер

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Samplika - Docker Deployment to Server" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Шаг 1: Остановка контейнера
Write-Host "[1/6] Остановка контейнера..." -ForegroundColor Yellow
docker compose down
if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка остановки контейнера!" -ForegroundColor Red
    exit 1
}
Write-Host "OK" -ForegroundColor Green
Write-Host ""

# Шаг 2: Создание образа с данными
Write-Host "[2/6] Сохранение контейнера с данными..." -ForegroundColor Yellow
docker commit samplika_api samplika-api-with-data:latest
if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка создания образа!" -ForegroundColor Red
    exit 1
}
Write-Host "OK" -ForegroundColor Green
Write-Host ""

# Шаг 3: Экспорт образа
Write-Host "[3/6] Экспорт образа (это займет время)..." -ForegroundColor Yellow
docker save samplika-api-with-data:latest -o samplika-full-export.tar
if ($LASTEXITCODE -ne 0) {
    Write-Host "Ошибка экспорта образа!" -ForegroundColor Red
    exit 1
}
Write-Host "OK" -ForegroundColor Green
Write-Host ""

# Шаг 4: Подготовка файлов деплоя
Write-Host "[4/6] Подготовка файлов деплоя..." -ForegroundColor Yellow
if (-not (Test-Path "deploy_package")) {
    New-Item -ItemType Directory -Path "deploy_package" -Force | Out-Null
}
Copy-Item "docker-compose.yml" "deploy_package\" -Force
Copy-Item "samplika-full-export.tar" "deploy_package\" -Force
Write-Host "OK" -ForegroundColor Green
Write-Host ""

# Шаг 5: Информация для деплоя
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  Готово! Файлы для деплоя:" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Папка: C:\sample_registry\deploy_package\" -ForegroundColor White
Write-Host "    - samplika-full-export.tar" -ForegroundColor Gray
Write-Host "    - docker-compose.yml" -ForegroundColor Gray
Write-Host ""
Write-Host "  Загрузите на сервер через WinSCP или SCP:" -ForegroundColor Yellow
Write-Host "    scp deploy_package\* root@89.127.210.79:/opt/samplika/" -ForegroundColor Gray
Write-Host ""
Write-Host "  На сервере выполните:" -ForegroundColor Yellow
Write-Host "    ssh root@89.127.210.79" -ForegroundColor Gray
Write-Host "    cd /opt/samplika" -ForegroundColor Gray
Write-Host "    docker load -i samplika-full-export.tar" -ForegroundColor Gray
Write-Host "    docker compose up -d" -ForegroundColor Gray
Write-Host "    curl http://localhost" -ForegroundColor Gray
Write-Host ""
Write-Host "============================================" -ForegroundColor Cyan
Write-Host ""

# Шаг 6: Предложение скопировать команды
$copy = Read-Host "Скопировать команды для сервера в буфер? (y/n)"
if ($copy -eq 'y' -or $copy -eq 'Y') {
    $commands = @"
# На сервере:
cd /opt/samplika
docker load -i samplika-full-export.tar
docker compose up -d
docker compose ps
curl http://localhost
"@
    $commands | Set-Clipboard
    Write-Host "Команды скопированы в буфер!" -ForegroundColor Green
}

Write-Host ""
Write-Host "Нажмите любую клавишу для завершения..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
