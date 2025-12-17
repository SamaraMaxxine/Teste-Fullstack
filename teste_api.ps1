# Script PowerShell para testar a API
# Execute: .\teste_api.ps1

Write-Host "🧪 Testando API do ZapSign..." -ForegroundColor Cyan

$baseUrl = "http://localhost:8000"
$apiUrl = "$baseUrl/api"

function Test-Backend {
    Write-Host "`n1. Testando conexão com backend..." -ForegroundColor Yellow
    
    try {
        $response = Invoke-WebRequest -Uri "$baseUrl/admin/" -Method Head -TimeoutSec 10
        Write-Host "✅ Backend está rodando - Status: $($response.StatusCode)" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "❌ Backend não está acessível: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Test-Login {
    Write-Host "`n2. Testando login..." -ForegroundColor Yellow
    
    $loginData = @{
        username = "admin"
        password = "admin123"
    } | ConvertTo-Json
    
    try {
        $response = Invoke-WebRequest -Uri "$apiUrl/auth/token/" -Method Post -Body $loginData -ContentType "application/json" -TimeoutSec 10
        $tokenData = $response.Content | ConvertFrom-Json
        Write-Host "✅ Login realizado com sucesso" -ForegroundColor Green
        return $tokenData.access
    } catch {
        Write-Host "❌ Erro no login: $($_.Exception.Message)" -ForegroundColor Red
        
        # Tentar criar usuário
        Write-Host "Tentando criar usuário..." -ForegroundColor Yellow
        $registerData = @{
            username = "admin"
            password = "admin123"
            email = "admin@teste.com"
        } | ConvertTo-Json
        
        try {
            $registerResponse = Invoke-WebRequest -Uri "$apiUrl/auth/register/" -Method Post -Body $registerData -ContentType "application/json" -TimeoutSec 10
            Write-Host "✅ Usuário criado com sucesso" -ForegroundColor Green
            
            # Tentar login novamente
            $loginResponse = Invoke-WebRequest -Uri "$apiUrl/auth/token/" -Method Post -Body $loginData -ContentType "application/json" -TimeoutSec 10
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
    
    Write-Host "`n3. Testando empresas..." -ForegroundColor Yellow
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    try {
        $response = Invoke-WebRequest -Uri "$apiUrl/companies/" -Method Get -Headers $headers -TimeoutSec 10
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
                $createResponse = Invoke-WebRequest -Uri "$apiUrl/companies/" -Method Post -Body $companyData -ContentType "application/json" -Headers $headers -TimeoutSec 10
                $company = $createResponse.Content | ConvertFrom-Json
                Write-Host "✅ Empresa criada: $($company.name) (ID: $($company.id))" -ForegroundColor Green
                return $company.id
            } catch {
                Write-Host "❌ Erro ao criar empresa: $($_.Exception.Message)" -ForegroundColor Red
                return $null
            }
        } else {
            foreach ($company in $companiesList) {
                Write-Host "  - $($company.name) (ID: $($company.id))" -ForegroundColor Cyan
                if ($company.api_token) {
                    Write-Host "    Token: $($company.api_token.Substring(0, 20))..." -ForegroundColor Gray
                } else {
                    Write-Host "    ⚠️ Sem token da ZapSign" -ForegroundColor Yellow
                }
            }
            return $companiesList[0].id
        }
    } catch {
        Write-Host "❌ Erro ao listar empresas: $($_.Exception.Message)" -ForegroundColor Red
        return $null
    }
}

function Test-Documents {
    param($token)
    
    Write-Host "`n4. Testando listagem de documentos..." -ForegroundColor Yellow
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    try {
        $response = Invoke-WebRequest -Uri "$apiUrl/documents/" -Method Get -Headers $headers -TimeoutSec 10
        $documents = $response.Content | ConvertFrom-Json
        $documentsList = if ($documents.results) { $documents.results } else { $documents }
        
        Write-Host "✅ Documentos encontrados: $($documentsList.Count)" -ForegroundColor Green
        
        foreach ($doc in $documentsList) {
            Write-Host "  - $($doc.name) (ID: $($doc.id), Status: $($doc.status))" -ForegroundColor Cyan
        }
        
        return $true
    } catch {
        Write-Host "❌ Erro ao listar documentos: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Test-CreateDocument {
    param($token, $companyId)
    
    Write-Host "`n5. Testando criação de documento..." -ForegroundColor Yellow
    
    $headers = @{
        Authorization = "Bearer $token"
    }
    
    $documentData = @{
        name = "Documento Teste PowerShell"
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
        Write-Host "Enviando dados do documento..." -ForegroundColor Gray
        $response = Invoke-WebRequest -Uri "$apiUrl/documents/" -Method Post -Body $documentData -ContentType "application/json" -Headers $headers -TimeoutSec 30
        
        $document = $response.Content | ConvertFrom-Json
        Write-Host "✅ Documento criado com sucesso!" -ForegroundColor Green
        Write-Host "  ID: $($document.id)" -ForegroundColor Cyan
        Write-Host "  Nome: $($document.name)" -ForegroundColor Cyan
        Write-Host "  Status: $($document.status)" -ForegroundColor Cyan
        Write-Host "  Open ID: $($document.open_id)" -ForegroundColor Cyan
        
        return $true
    } catch {
        Write-Host "❌ Erro ao criar documento: $($_.Exception.Message)" -ForegroundColor Red
        
        if ($_.Exception.Response) {
            $errorContent = $_.Exception.Response.GetResponseStream()
            $reader = New-Object System.IO.StreamReader($errorContent)
            $errorText = $reader.ReadToEnd()
            Write-Host "Detalhes do erro:" -ForegroundColor Red
            Write-Host $errorText -ForegroundColor Red
        }
        
        return $false
    }
}

# Executar testes
Write-Host "🚀 Iniciando testes da API..." -ForegroundColor Cyan

# 1. Testar backend
if (-not (Test-Backend)) {
    Write-Host "`n❌ Backend não está acessível. Verifique se está rodando:" -ForegroundColor Red
    Write-Host "   docker compose -f ops/docker-compose.yml up" -ForegroundColor Yellow
    exit 1
}

# 2. Testar login
$token = Test-Login
if (-not $token) {
    Write-Host "`n❌ Problema com autenticação. Verifique usuários." -ForegroundColor Red
    exit 1
}

# 3. Testar empresas
$companyId = Test-Companies -token $token
if (-not $companyId) {
    Write-Host "`n❌ Problema com empresas." -ForegroundColor Red
    exit 1
}

# 4. Testar listagem de documentos
if (-not (Test-Documents -token $token)) {
    Write-Host "`n❌ Problema na listagem de documentos." -ForegroundColor Red
    exit 1
}

# 5. Testar criação de documento
if (-not (Test-CreateDocument -token $token -companyId $companyId)) {
    Write-Host "`n❌ Problema na criação de documentos." -ForegroundColor Red
    exit 1
}

# Sucesso
Write-Host "`n🎉 Todos os testes passaram!" -ForegroundColor Green
Write-Host "✅ Sistema está funcionando corretamente" -ForegroundColor Green
Write-Host "`nSe ainda há problemas no frontend, verifique:" -ForegroundColor Yellow
Write-Host "1. Console do navegador (F12)" -ForegroundColor Gray
Write-Host "2. Network tab para ver requisições" -ForegroundColor Gray
Write-Host "3. Se o token JWT está sendo enviado corretamente" -ForegroundColor Gray


