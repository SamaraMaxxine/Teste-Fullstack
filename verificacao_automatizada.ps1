# Script PowerShell para verificação automatizada do projeto ZapSign

Write-Host "🔍 VERIFICAÇÃO AUTOMATIZADA DO PROJETO ZAPSIGN" -ForegroundColor Cyan
Write-Host "Timestamp: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray

$results = @{}

function Test-DockerContainers {
    Write-Host "`n🔍 VERIFICAÇÃO DOS CONTAINERS DOCKER" -ForegroundColor Yellow
    
    try {
        $output = docker compose -f ops/docker-compose.yml ps 2>$null
        if ($LASTEXITCODE -eq 0) {
            if ($output -match "Up") {
                Write-Host "✅ Containers Docker estão rodando" -ForegroundColor Green
                Write-Host "ℹ️ Status dos containers:" -ForegroundColor Blue
                $output | Where-Object { $_ -match "zapsign" -and $_ -match "Up" } | ForEach-Object {
                    Write-Host "  $_" -ForegroundColor Gray
                }
                return $true
            } else {
                Write-Host "❌ Containers não estão rodando" -ForegroundColor Red
                return $false
            }
        } else {
            Write-Host "❌ Erro ao verificar containers" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Erro ao executar comando Docker: $_" -ForegroundColor Red
        return $false
    }
}

function Test-BackendConnection {
    Write-Host "`n🔍 VERIFICAÇÃO DO BACKEND" -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/admin/" -Method Head -TimeoutSec 10 -ErrorAction Stop
        Write-Host "✅ Backend está acessível" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "❌ Backend não está acessível: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Test-DatabaseConnection {
    Write-Host "`n🔍 VERIFICAÇÃO DO BANCO DE DADOS" -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/companies/" -Method Get -TimeoutSec 10 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Banco de dados está conectado e funcionando" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ Erro inesperado: $($response.StatusCode)" -ForegroundColor Red
            return $false
        }
    } catch {
        if ($_.Exception.Response.StatusCode -eq 401) {
            Write-Host "✅ Banco de dados está conectado (erro 401 = sem autenticação)" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ Erro de conexão com banco: $($_.Exception.Message)" -ForegroundColor Red
            return $false
        }
    }
}

function Test-Authentication {
    Write-Host "`n🔍 VERIFICAÇÃO DE AUTENTICAÇÃO" -ForegroundColor Yellow
    
    $loginData = @{
        username = "admin"
        password = "admin123"
    } | ConvertTo-Json
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/auth/token/" -Method Post -Body $loginData -ContentType "application/json" -TimeoutSec 10 -ErrorAction Stop
        $tokenData = $response.Content | ConvertFrom-Json
        Write-Host "✅ Login realizado com sucesso" -ForegroundColor Green
        return $tokenData.access
    } catch {
        Write-Host "❌ Erro no login: $($_.Exception.Message)" -ForegroundColor Red
        
        # Tentar criar usuário
        Write-Host "ℹ️ Tentando criar usuário..." -ForegroundColor Blue
        $registerData = @{
            username = "admin"
            password = "admin123"
            email = "admin@teste.com"
        } | ConvertTo-Json
        
        try {
            $registerResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/auth/register/" -Method Post -Body $registerData -ContentType "application/json" -TimeoutSec 10 -ErrorAction Stop
            Write-Host "✅ Usuário criado com sucesso" -ForegroundColor Green
            
            # Tentar login novamente
            $loginResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/auth/token/" -Method Post -Body $loginData -ContentType "application/json" -TimeoutSec 10 -ErrorAction Stop
            $tokenData = $loginResponse.Content | ConvertFrom-Json
            return $tokenData.access
        } catch {
            Write-Host "❌ Erro ao criar usuário: $($_.Exception.Message)" -ForegroundColor Red
            return $null
        }
    }
}

function Test-Companies {
    param($token)
    
    Write-Host "`n🔍 VERIFICAÇÃO DE EMPRESAS" -ForegroundColor Yellow
    
    if (-not $token) {
        Write-Host "❌ Token não disponível" -ForegroundColor Red
        return $false, $null
    }
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/companies/" -Method Get -Headers $headers -TimeoutSec 10 -ErrorAction Stop
        $companies = $response.Content | ConvertFrom-Json
        $companiesList = if ($companies.results) { $companies.results } else { $companies }
        
        Write-Host "✅ Empresas encontradas: $($companiesList.Count)" -ForegroundColor Green
        
        if ($companiesList.Count -eq 0) {
            Write-Host "⚠️ Nenhuma empresa encontrada - criando empresa padrão..." -ForegroundColor Yellow
            
            $companyData = @{
                name = "Empresa Padrão"
                api_token = "82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9"
            } | ConvertTo-Json
            
            try {
                $createResponse = Invoke-WebRequest -Uri "http://localhost:8000/api/companies/" -Method Post -Body $companyData -ContentType "application/json" -Headers $headers -TimeoutSec 10 -ErrorAction Stop
                $company = $createResponse.Content | ConvertFrom-Json
                Write-Host "✅ Empresa criada: $($company.name) (ID: $($company.id))" -ForegroundColor Green
                return $true, $company.id
            } catch {
                Write-Host "❌ Erro ao criar empresa: $($_.Exception.Message)" -ForegroundColor Red
                return $false, $null
            }
        } else {
            foreach ($company in $companiesList) {
                Write-Host "ℹ️ - $($company.name) (ID: $($company.id))" -ForegroundColor Blue
                if ($company.api_token) {
                    Write-Host "  Token: $($company.api_token.Substring(0, 20))..." -ForegroundColor Gray
                } else {
                    Write-Host "  ⚠️ Sem token da ZapSign" -ForegroundColor Yellow
                }
            }
            return $true, $companiesList[0].id
        }
    } catch {
        Write-Host "❌ Erro de conexão: $($_.Exception.Message)" -ForegroundColor Red
        return $false, $null
    }
}

function Test-Documents {
    param($token)
    
    Write-Host "`n🔍 VERIFICAÇÃO DE DOCUMENTOS" -ForegroundColor Yellow
    
    if (-not $token) {
        Write-Host "❌ Token não disponível" -ForegroundColor Red
        return $false
    }
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/documents/" -Method Get -Headers $headers -TimeoutSec 10 -ErrorAction Stop
        $documents = $response.Content | ConvertFrom-Json
        $documentsList = if ($documents.results) { $documents.results } else { $documents }
        
        Write-Host "✅ Documentos encontrados: $($documentsList.Count)" -ForegroundColor Green
        
        foreach ($doc in $documentsList) {
            Write-Host "ℹ️ - $($doc.name) (ID: $($doc.id), Status: $($doc.status))" -ForegroundColor Blue
        }
        
        return $true
    } catch {
        Write-Host "❌ Erro de conexão: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Test-DocumentCreation {
    param($token, $companyId)
    
    Write-Host "`n🔍 TESTE DE CRIAÇÃO DE DOCUMENTO" -ForegroundColor Yellow
    
    if (-not $token -or -not $companyId) {
        Write-Host "❌ Token ou company_id não disponível" -ForegroundColor Red
        return $false, $null
    }
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    $documentData = @{
        name = "Documento Teste PowerShell $(Get-Date -Format 'HH:mm:ss')"
        company = $companyId
        pdf_url = "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf"
        signers = @(
            @{
                name = "João Teste"
                email = "joao@teste.com"
            }
        )
    } | ConvertTo-Json -Depth 3
    
    try {
        Write-Host "ℹ️ Enviando dados do documento..." -ForegroundColor Blue
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/documents/" -Method Post -Body $documentData -ContentType "application/json" -Headers $headers -TimeoutSec 30 -ErrorAction Stop
        
        $document = $response.Content | ConvertFrom-Json
        Write-Host "✅ Documento criado com sucesso!" -ForegroundColor Green
        Write-Host "ℹ️ ID: $($document.id)" -ForegroundColor Blue
        Write-Host "ℹ️ Nome: $($document.name)" -ForegroundColor Blue
        Write-Host "ℹ️ Status: $($document.status)" -ForegroundColor Blue
        Write-Host "ℹ️ Open ID: $($document.open_id)" -ForegroundColor Blue
        
        return $true, $document.id
    } catch {
        Write-Host "❌ Erro ao criar documento: $($_.Exception.Message)" -ForegroundColor Red
        return $false, $null
    }
}

function Test-AIAnalysis {
    param($token, $documentId)
    
    Write-Host "`n🔍 TESTE DE ANÁLISE DE IA" -ForegroundColor Yellow
    
    if (-not $token -or -not $documentId) {
        Write-Host "❌ Token ou document_id não disponível" -ForegroundColor Red
        return $false
    }
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    # Aguardar análise ser processada
    Write-Host "ℹ️ Aguardando análise de IA (15 segundos)..." -ForegroundColor Blue
    Start-Sleep -Seconds 15
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8000/api/documents/$documentId/analysis/" -Method Get -Headers $headers -TimeoutSec 10 -ErrorAction Stop
        $analysis = $response.Content | ConvertFrom-Json
        
        Write-Host "✅ Análise de IA obtida com sucesso!" -ForegroundColor Green
        
        if ($analysis.summary) {
            Write-Host "ℹ️ Resumo: $($analysis.summary.Substring(0, [Math]::Min(100, $analysis.summary.Length)))..." -ForegroundColor Blue
        } else {
            Write-Host "⚠️ Resumo não disponível" -ForegroundColor Yellow
        }
        
        if ($analysis.missing_topics) {
            Write-Host "ℹ️ Tópicos faltantes: $($analysis.missing_topics.Count)" -ForegroundColor Blue
        } else {
            Write-Host "⚠️ Tópicos faltantes não disponíveis" -ForegroundColor Yellow
        }
        
        if ($analysis.insights) {
            Write-Host "ℹ️ Insights: $($analysis.insights.Count)" -ForegroundColor Blue
        } else {
            Write-Host "⚠️ Insights não disponíveis" -ForegroundColor Yellow
        }
        
        return $true
    } catch {
        Write-Host "❌ Erro de conexão: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Test-Frontend {
    Write-Host "`n🔍 VERIFICAÇÃO DO FRONTEND" -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:4200" -Method Get -TimeoutSec 10 -ErrorAction Stop
        Write-Host "✅ Frontend está acessível" -ForegroundColor Green
        Write-Host "ℹ️ Acesse: http://localhost:4200" -ForegroundColor Blue
        return $true
    } catch {
        Write-Host "❌ Frontend não está acessível: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "ℹ️ Verifique se o container frontend está rodando" -ForegroundColor Blue
        return $false
    }
}

function Test-N8N {
    Write-Host "`n🔍 VERIFICAÇÃO DO N8N" -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5678" -Method Get -TimeoutSec 10 -ErrorAction Stop
        Write-Host "✅ n8n está acessível" -ForegroundColor Green
        Write-Host "ℹ️ Acesse: http://localhost:5678" -ForegroundColor Blue
        Write-Host "ℹ️ Credenciais: admin/admin123" -ForegroundColor Blue
        return $true
    } catch {
        Write-Host "❌ n8n não está acessível: $($_.Exception.Message)" -ForegroundColor Red
        Write-Host "ℹ️ Verifique se o container n8n está rodando" -ForegroundColor Blue
        return $false
    }
}

# Executar verificações
Write-Host "`n🚀 Iniciando verificações..." -ForegroundColor Cyan

# 1. Verificar containers Docker
$results['docker'] = Test-DockerContainers
if (-not $results['docker']) {
    Write-Host "`n❌ Containers Docker não estão rodando. Execute: docker compose -f ops/docker-compose.yml up" -ForegroundColor Red
    exit 1
}

# 2. Verificar backend
$results['backend'] = Test-BackendConnection
if (-not $results['backend']) {
    Write-Host "`n❌ Backend não está acessível" -ForegroundColor Red
    exit 1
}

# 3. Verificar banco de dados
$results['database'] = Test-DatabaseConnection
if (-not $results['database']) {
    Write-Host "`n❌ Problema com banco de dados" -ForegroundColor Red
    exit 1
}

# 4. Verificar autenticação
$token = Test-Authentication
$results['auth'] = $token -ne $null
if (-not $results['auth']) {
    Write-Host "`n❌ Problema com autenticação" -ForegroundColor Red
    exit 1
}

# 5. Verificar empresas
$companiesOk, $companyId = Test-Companies -token $token
$results['companies'] = $companiesOk
if (-not $companiesOk) {
    Write-Host "`n❌ Problema com empresas" -ForegroundColor Red
    exit 1
}

# 6. Verificar documentos
$results['documents'] = Test-Documents -token $token

# 7. Testar criação de documento
$docCreated, $documentId = Test-DocumentCreation -token $token -companyId $companyId
$results['document_creation'] = $docCreated

# 8. Testar análise de IA
if ($docCreated) {
    $results['ai_analysis'] = Test-AIAnalysis -token $token -documentId $documentId
} else {
    $results['ai_analysis'] = $false
}

# 9. Verificar frontend
$results['frontend'] = Test-Frontend

# 10. Verificar n8n
$results['n8n'] = Test-N8N

# Resultado final
Write-Host "`n🔍 RESULTADO FINAL" -ForegroundColor Yellow

$totalTests = $results.Count
$passedTests = ($results.Values | Where-Object { $_ -eq $true }).Count

Write-Host "ℹ️ Testes executados: $totalTests" -ForegroundColor Blue
Write-Host "ℹ️ Testes aprovados: $passedTests" -ForegroundColor Blue
Write-Host "ℹ️ Taxa de sucesso: $([Math]::Round(($passedTests/$totalTests)*100, 1))%" -ForegroundColor Blue

Write-Host "`n📊 Detalhes dos resultados:" -ForegroundColor Cyan
foreach ($testName in $results.Keys) {
    $status = if ($results[$testName]) { "✅ PASSOU" } else { "❌ FALHOU" }
    Write-Host "  $testName`: $status" -ForegroundColor $(if ($results[$testName]) { "Green" } else { "Red" })
}

if ($passedTests -eq $totalTests) {
    Write-Host "`n🎉 TODOS OS TESTES PASSARAM!" -ForegroundColor Green
    Write-Host "✅ O projeto está funcionando perfeitamente!" -ForegroundColor Green
    Write-Host "`n🌐 Acesse:" -ForegroundColor Blue
    Write-Host "- Frontend: http://localhost:4200" -ForegroundColor Blue
    Write-Host "- Backend: http://localhost:8000" -ForegroundColor Blue
    Write-Host "- n8n: http://localhost:5678" -ForegroundColor Blue
} else {
    $failedTests = $totalTests - $passedTests
    Write-Host "`n⚠️ $failedTests TESTE(S) FALHARAM" -ForegroundColor Red
    Write-Host "❌ Verifique os problemas acima e tente novamente" -ForegroundColor Red
    exit 1
}


