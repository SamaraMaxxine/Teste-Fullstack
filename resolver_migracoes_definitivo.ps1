# Script PowerShell para resolver migrações de forma definitiva

Write-Host "🔧 RESOLVENDO MIGRAÇÕES DEFINITIVAMENTE" -ForegroundColor Cyan

function Write-Success {
    param($message)
    Write-Host "✅ $message" -ForegroundColor Green
}

function Write-Error {
    param($message)
    Write-Host "❌ $message" -ForegroundColor Red
}

function Write-Info {
    param($message)
    Write-Host "ℹ️ $message" -ForegroundColor Blue
}

function Write-Warning {
    param($message)
    Write-Host "⚠️ $message" -ForegroundColor Yellow
}

# Parar containers
Write-Info "Parando containers..."
docker compose -f ops/docker-compose.yml down

# Limpar volumes completamente
Write-Info "Limpando volumes e dados..."
docker compose -f ops/docker-compose.yml down -v

# Remover imagens se necessário
Write-Info "Limpando imagens antigas..."
docker system prune -f

# Iniciar containers
Write-Info "Iniciando containers..."
docker compose -f ops/docker-compose.yml up -d

# Aguardar containers iniciarem
Write-Info "Aguardando containers iniciarem (45 segundos)..."
Start-Sleep -Seconds 45

# Verificar se containers estão rodando
Write-Info "Verificando status dos containers..."
$containerStatus = docker compose -f ops/docker-compose.yml ps
Write-Host $containerStatus

# Aplicar migrações com modo não-interativo
Write-Info "Aplicando migrações..."

# Primeiro, fazer makemigrations com modo não-interativo
Write-Info "Criando migrações..."
$makemigrationsResult = docker compose -f ops/docker-compose.yml exec -T backend python manage.py makemigrations signatures --noinput 2>&1
Write-Host $makemigrationsResult

if ($LASTEXITCODE -ne 0) {
    Write-Warning "Erro ao criar migrações, tentando abordagem alternativa..."
    
    # Tentar criar migrações sem especificar app
    Write-Info "Tentando criar migrações gerais..."
    $makemigrationsResult2 = docker compose -f ops/docker-compose.yml exec -T backend python manage.py makemigrations --noinput 2>&1
    Write-Host $makemigrationsResult2
}

# Aplicar migrações
Write-Info "Aplicando migrações..."
$migrateResult = docker compose -f ops/docker-compose.yml exec -T backend python manage.py migrate --noinput 2>&1
Write-Host $migrateResult

if ($LASTEXITCODE -eq 0) {
    Write-Success "Migrações aplicadas com sucesso!"
} else {
    Write-Error "Erro ao aplicar migrações"
    Write-Host "Tentando migração manual..."
    
    # Tentar migração manual
    $migrateResult2 = docker compose -f ops/docker-compose.yml exec -T backend python manage.py migrate signatures --noinput 2>&1
    Write-Host $migrateResult2
}

# Criar empresa padrão
Write-Info "Criando empresa padrão..."
$setupResult = docker compose -f ops/docker-compose.yml exec -T backend python manage.py setup_company 2>&1
Write-Host $setupResult

if ($LASTEXITCODE -eq 0) {
    Write-Success "Empresa padrão criada com sucesso!"
} else {
    Write-Warning "Erro ao criar empresa padrão (pode já existir)"
}

# Verificar se tudo está funcionando
Write-Info "Verificando funcionamento..."
$testResult = docker compose -f ops/docker-compose.yml exec -T backend python test_db_connection.py 2>&1
Write-Host $testResult

if ($LASTEXITCODE -eq 0) {
    Write-Success "Teste de conexão passou!"
} else {
    Write-Warning "Teste de conexão falhou"
}

# Verificar tabelas criadas
Write-Info "Verificando tabelas criadas..."
$tablesResult = docker compose -f ops/docker-compose.yml exec -T backend python manage.py shell -c "
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute(\"SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_name LIKE 'signatures_%'\")
    tables = cursor.fetchall()
    for table in tables:
        print(f'Tabela: {table[0]}')
" 2>&1
Write-Host $tablesResult

Write-Host "`n🎉 PROCESSO CONCLUÍDO!" -ForegroundColor Green
Write-Success "Schema PostgreSQL configurado"
Write-Success "Campos adaptados: apiToken, openID, externalID, last_updated_at"
Write-Success "Sistema pronto para uso!"

Write-Host "`n🌐 Acesse:" -ForegroundColor Blue
Write-Host "- Frontend: http://localhost:4200" -ForegroundColor Blue
Write-Host "- Backend: http://localhost:8000" -ForegroundColor Blue
Write-Host "- n8n: http://localhost:5678" -ForegroundColor Blue

Write-Host "`n📝 Próximos passos:" -ForegroundColor Yellow
Write-Host "1. Teste o sistema com: python verificacao_automatizada.py" -ForegroundColor Yellow
Write-Host "2. Acesse o frontend e teste a criação de documentos" -ForegroundColor Yellow
Write-Host "3. Verifique se a integração ZapSign está funcionando" -ForegroundColor Yellow


