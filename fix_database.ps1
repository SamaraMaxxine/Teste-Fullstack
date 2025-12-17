# Script para corrigir problema de conexão com banco de dados
Write-Host "🔧 Corrigindo problema de conexão com PostgreSQL..." -ForegroundColor Yellow

# Parar containers existentes
Write-Host "📦 Parando containers existentes..." -ForegroundColor Blue
docker compose -f "ops\docker-compose.yml" down -v

# Aguardar um momento
Start-Sleep -Seconds 3

# Reconstruir e iniciar containers
Write-Host "🚀 Reconstruindo e iniciando containers..." -ForegroundColor Green
docker compose -f "ops\docker-compose.yml" up --build -d

# Aguardar containers iniciarem
Write-Host "⏳ Aguardando containers iniciarem..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Verificar status dos containers
Write-Host "📊 Status dos containers:" -ForegroundColor Cyan
docker compose -f "ops\docker-compose.yml" ps

# Testar conexão com banco
Write-Host "🔍 Testando conexão com banco de dados..." -ForegroundColor Blue
docker compose -f "ops\docker-compose.yml" exec backend python test_db_connection.py

Write-Host "✅ Processo concluído!" -ForegroundColor Green


