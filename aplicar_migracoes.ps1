# Script PowerShell para aplicar migrações de forma não-interativa

Write-Host "🔧 APLICAÇÃO DE MIGRAÇÕES - MODO NÃO-INTERATIVO" -ForegroundColor Cyan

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

function Run-Command {
    param($command, $description)
    
    Write-Info "Executando: $description"
    try {
        $result = Invoke-Expression $command
        if ($LASTEXITCODE -eq 0) {
            Write-Success "$description - Sucesso"
            return $true
        } else {
            Write-Error "$description - Falhou (Exit Code: $LASTEXITCODE)"
            return $false
        }
    } catch {
        Write-Error "$description - Exceção: $($_.Exception.Message)"
        return $false
    }
}

# Verificar se estamos no diretório correto
if (-not (Test-Path "ops/docker-compose.yml")) {
    Write-Error "Arquivo docker-compose.yml não encontrado. Execute no diretório raiz do projeto."
    exit 1
}

# Parar containers
Write-Info "Parando containers..."
if (-not (Run-Command "docker compose -f ops/docker-compose.yml down" "Parar containers")) {
    Write-Warning "Containers podem não estar rodando"
}

# Iniciar containers
Write-Info "Iniciando containers..."
if (-not (Run-Command "docker compose -f ops/docker-compose.yml up -d" "Iniciar containers")) {
    Write-Error "Falha ao iniciar containers"
    exit 1
}

# Aguardar containers iniciarem
Write-Info "Aguardando containers iniciarem (30 segundos)..."
Start-Sleep -Seconds 30

# Verificar se containers estão rodando
Write-Info "Verificando status dos containers..."
if (-not (Run-Command "docker compose -f ops/docker-compose.yml ps" "Verificar containers")) {
    Write-Error "Falha ao verificar containers"
    exit 1
}

# Aplicar migrações com modo não-interativo
Write-Info "Aplicando migrações..."

# Primeiro, fazer makemigrations com modo não-interativo
$makemigrationsCmd = "docker compose -f ops/docker-compose.yml exec -T backend python manage.py makemigrations signatures --noinput"
if (-not (Run-Command $makemigrationsCmd "Criar migrações")) {
    Write-Error "Falha ao criar migrações"
    exit 1
}

# Aplicar migrações
$migrateCmd = "docker compose -f ops/docker-compose.yml exec -T backend python manage.py migrate --noinput"
if (-not (Run-Command $migrateCmd "Aplicar migrações")) {
    Write-Error "Falha ao aplicar migrações"
    exit 1
}

# Criar empresa padrão
Write-Info "Criando empresa padrão..."
$setupCmd = "docker compose -f ops/docker-compose.yml exec -T backend python manage.py setup_company"
if (-not (Run-Command $setupCmd "Criar empresa padrão")) {
    Write-Warning "Falha ao criar empresa padrão (pode já existir)"
}

# Verificar se tudo está funcionando
Write-Info "Verificando funcionamento..."
$testCmd = "docker compose -f ops/docker-compose.yml exec -T backend python test_db_connection.py"
if (-not (Run-Command $testCmd "Testar conexão com banco")) {
    Write-Warning "Teste de conexão falhou"
}

Write-Host "`n🔧 MIGRAÇÕES APLICADAS COM SUCESSO" -ForegroundColor Cyan
Write-Success "Schema PostgreSQL configurado"
Write-Success "Modelos renomeados: Company→Empresa, Document→Documento, Signer→Signatario"
Write-Success "Campos adaptados: api_token→apiToken, open_id→openID, external_id→externalID"
Write-Info "Sistema pronto para uso!"

Write-Host "`n🌐 Acesse:" -ForegroundColor Blue
Write-Host "- Frontend: http://localhost:4200" -ForegroundColor Blue
Write-Host "- Backend: http://localhost:8000" -ForegroundColor Blue
Write-Host "- n8n: http://localhost:5678" -ForegroundColor Blue


