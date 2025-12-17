# Script para configurar os containers Docker do projeto ZapSign Challenge

Write-Host "🐳 Configurando Containers Docker - ZapSign Challenge" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Yellow

# Verificar se Docker está rodando
Write-Host "🔍 Verificando se Docker está rodando..." -ForegroundColor Cyan
try {
    $dockerVersion = docker --version
    Write-Host "✅ Docker encontrado: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker não está instalado ou não está rodando!" -ForegroundColor Red
    Write-Host "Por favor, instale o Docker Desktop e tente novamente." -ForegroundColor Yellow
    exit 1
}

# Verificar se Docker Compose está disponível
Write-Host "🔍 Verificando Docker Compose..." -ForegroundColor Cyan
try {
    $composeVersion = docker compose version
    Write-Host "✅ Docker Compose encontrado: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker Compose não está disponível!" -ForegroundColor Red
    exit 1
}

# Navegar para o diretório ops
Write-Host "📁 Navegando para o diretório ops..." -ForegroundColor Cyan
$opsPath = "ops"
if (Test-Path $opsPath) {
    Set-Location $opsPath
    Write-Host "✅ Diretório ops encontrado" -ForegroundColor Green
} else {
    Write-Host "❌ Diretório ops não encontrado!" -ForegroundColor Red
    Write-Host "Certifique-se de estar no diretório raiz do projeto." -ForegroundColor Yellow
    exit 1
}

# Verificar se o arquivo docker-compose.yml existe
Write-Host "📄 Verificando arquivo docker-compose.yml..." -ForegroundColor Cyan
if (Test-Path "docker-compose.yml") {
    Write-Host "✅ Arquivo docker-compose.yml encontrado" -ForegroundColor Green
} else {
    Write-Host "❌ Arquivo docker-compose.yml não encontrado!" -ForegroundColor Red
    exit 1
}

# Parar containers existentes
Write-Host "🛑 Parando containers existentes..." -ForegroundColor Cyan
try {
    docker compose down
    Write-Host "✅ Containers parados com sucesso" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Nenhum container em execução ou erro ao parar" -ForegroundColor Yellow
}

# Construir e iniciar todos os serviços
Write-Host "🚀 Construindo e iniciando todos os serviços..." -ForegroundColor Cyan
Write-Host "Isso pode levar alguns minutos na primeira execução..." -ForegroundColor Yellow

try {
    docker compose up --build -d
    Write-Host "✅ Serviços iniciados com sucesso!" -ForegroundColor Green
} catch {
    Write-Host "❌ Erro ao iniciar os serviços!" -ForegroundColor Red
    Write-Host "Verifique os logs com: docker compose logs" -ForegroundColor Yellow
    exit 1
}

# Aguardar um pouco para os serviços inicializarem
Write-Host "⏳ Aguardando inicialização dos serviços..." -ForegroundColor Cyan
Start-Sleep -Seconds 10

# Verificar status dos containers
Write-Host "📊 Verificando status dos containers..." -ForegroundColor Cyan
try {
    docker compose ps
} catch {
    Write-Host "⚠️  Erro ao verificar status dos containers" -ForegroundColor Yellow
}

# Verificar logs do banco de dados
Write-Host "🗄️  Verificando logs do PostgreSQL..." -ForegroundColor Cyan
try {
    $dbLogs = docker compose logs db --tail=5
    Write-Host "Logs do PostgreSQL:" -ForegroundColor White
    Write-Host $dbLogs -ForegroundColor Gray
} catch {
    Write-Host "⚠️  Erro ao verificar logs do PostgreSQL" -ForegroundColor Yellow
}

# Verificar logs do backend
Write-Host "🐍 Verificando logs do Backend Django..." -ForegroundColor Cyan
try {
    $backendLogs = docker compose logs backend --tail=5
    Write-Host "Logs do Backend:" -ForegroundColor White
    Write-Host $backendLogs -ForegroundColor Gray
} catch {
    Write-Host "⚠️  Erro ao verificar logs do Backend" -ForegroundColor Yellow
}

# Verificar logs do n8n
Write-Host "🔧 Verificando logs do n8n..." -ForegroundColor Cyan
try {
    $n8nLogs = docker compose logs n8n --tail=5
    Write-Host "Logs do n8n:" -ForegroundColor White
    Write-Host $n8nLogs -ForegroundColor Gray
} catch {
    Write-Host "⚠️  Erro ao verificar logs do n8n" -ForegroundColor Yellow
}

# Configuração inicial do Django
Write-Host "⚙️  Executando configuração inicial do Django..." -ForegroundColor Cyan

# Aguardar o backend estar pronto
Write-Host "⏳ Aguardando backend estar pronto..." -ForegroundColor Cyan
Start-Sleep -Seconds 15

# Executar migrações
Write-Host "🔄 Executando migrações do banco de dados..." -ForegroundColor Cyan
try {
    docker compose exec backend python manage.py migrate
    Write-Host "✅ Migrações executadas com sucesso" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Erro ao executar migrações" -ForegroundColor Yellow
}

# Configurar empresa padrão
Write-Host "🏢 Configurando empresa padrão..." -ForegroundColor Cyan
try {
    docker compose exec backend python manage.py setup_company
    Write-Host "✅ Empresa padrão configurada" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Erro ao configurar empresa padrão" -ForegroundColor Yellow
}

# Testar conexões
Write-Host "🧪 Testando conexões..." -ForegroundColor Cyan

# Testar PostgreSQL
Write-Host "🗄️  Testando conexão com PostgreSQL..." -ForegroundColor Cyan
try {
    docker compose exec backend python test_db_connection.py
    Write-Host "✅ Conexão com PostgreSQL OK" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Erro na conexão com PostgreSQL" -ForegroundColor Yellow
}

# Testar ZapSign
Write-Host "📝 Testando conexão com ZapSign..." -ForegroundColor Cyan
try {
    docker compose exec backend python test_zapsign_connection.py
    Write-Host "✅ Conexão com ZapSign OK" -ForegroundColor Green
} catch {
    Write-Host "⚠️  Erro na conexão com ZapSign" -ForegroundColor Yellow
}

# Resumo final
Write-Host "`n" + "=" * 60 -ForegroundColor Yellow
Write-Host "🎉 CONFIGURAÇÃO CONCLUÍDA!" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Yellow

Write-Host "`n🌐 URLs de Acesso:" -ForegroundColor Cyan
Write-Host "• Frontend Angular: http://localhost:4200" -ForegroundColor White
Write-Host "• Backend Django: http://localhost:8000" -ForegroundColor White
Write-Host "• Admin Django: http://localhost:8000/admin" -ForegroundColor White
Write-Host "• n8n: http://localhost:5678 (admin/admin123)" -ForegroundColor White
Write-Host "• PostgreSQL: localhost:5433" -ForegroundColor White

Write-Host "`n🔧 Comandos Úteis:" -ForegroundColor Cyan
Write-Host "• Ver logs: docker compose logs -f" -ForegroundColor White
Write-Host "• Parar serviços: docker compose down" -ForegroundColor White
Write-Host "• Reiniciar: docker compose restart" -ForegroundColor White
Write-Host "• Status: docker compose ps" -ForegroundColor White

Write-Host "`n📝 Próximos Passos:" -ForegroundColor Cyan
Write-Host "1. Acesse http://localhost:8000/admin e crie um superusuário" -ForegroundColor White
Write-Host "2. Acesse http://localhost:5678 e configure o workflow n8n" -ForegroundColor White
Write-Host "3. Teste o sistema completo" -ForegroundColor White

Write-Host "`n✅ Configuração dos containers Docker concluída com sucesso!" -ForegroundColor Green

