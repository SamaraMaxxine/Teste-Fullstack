# Script PowerShell simples para aplicar migrações

Write-Host "🔧 APLICANDO MIGRAÇÕES SIMPLES" -ForegroundColor Cyan

# Parar containers
Write-Host "Parando containers..." -ForegroundColor Yellow
docker compose -f ops/docker-compose.yml down

# Limpar volumes
Write-Host "Limpando volumes..." -ForegroundColor Yellow
docker compose -f ops/docker-compose.yml down -v

# Iniciar containers
Write-Host "Iniciando containers..." -ForegroundColor Yellow
docker compose -f ops/docker-compose.yml up -d

# Aguardar
Write-Host "Aguardando containers iniciarem..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Aplicar migrações
Write-Host "Aplicando migrações..." -ForegroundColor Yellow
docker compose -f ops/docker-compose.yml exec -T backend python manage.py makemigrations signatures --noinput
docker compose -f ops/docker-compose.yml exec -T backend python manage.py migrate --noinput

# Criar empresa padrão
Write-Host "Criando empresa padrão..." -ForegroundColor Yellow
docker compose -f ops/docker-compose.yml exec -T backend python manage.py setup_company

Write-Host "✅ Migrações aplicadas com sucesso!" -ForegroundColor Green
Write-Host "🌐 Sistema pronto para uso!" -ForegroundColor Green


