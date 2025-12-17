# 🧪 Teste da API com Comandos Nativos

## 🚀 Como Testar a API sem Dependências Python

### **Passo 1: Verificar se o Backend está Rodando**

```bash
# Verificar containers Docker
docker compose -f ops/docker-compose.yml ps

# Verificar logs do backend
docker compose -f ops/docker-compose.yml logs backend --tail=10
```

**✅ Esperado**: Todos os containers devem estar "Up"

### **Passo 2: Testar Conexão com Backend**

```bash
# Testar se o backend responde
curl -I http://localhost:8000/admin/

# Ou usar PowerShell
Invoke-WebRequest -Uri "http://localhost:8000/admin/" -Method Head
```

**✅ Esperado**: Status 200, 302 ou 404 (qualquer um indica que está rodando)

### **Passo 3: Criar Usuário (se necessário)**

```bash
# Criar usuário via API
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"admin\", \"password\": \"admin123\", \"email\": \"admin@teste.com\"}"
```

**✅ Esperado**: Status 201 com mensagem de sucesso

### **Passo 4: Fazer Login e Obter Token**

```bash
# Fazer login
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"admin\", \"password\": \"admin123\"}"
```

**✅ Esperado**: Status 200 com token JWT

**Exemplo de resposta**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### **Passo 5: Testar Listagem de Empresas**

```bash
# Substitua SEU_TOKEN pelo token retornado no passo anterior
curl -X GET http://localhost:8000/api/companies/ \
  -H "Authorization: Bearer SEU_TOKEN"
```

**✅ Esperado**: Status 200 com lista de empresas

### **Passo 6: Criar Empresa (se não existir)**

```bash
# Criar empresa
curl -X POST http://localhost:8000/api/companies/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN" \
  -d "{\"name\": \"Empresa Teste\", \"api_token\": \"82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9\"}"
```

**✅ Esperado**: Status 201 com dados da empresa criada

### **Passo 7: Testar Listagem de Documentos**

```bash
# Listar documentos
curl -X GET http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer SEU_TOKEN"
```

**✅ Esperado**: Status 200 com lista de documentos (pode estar vazia)

### **Passo 8: Testar Criação de Documento**

```bash
# Criar documento (substitua COMPANY_ID pelo ID da empresa)
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN" \
  -d "{
    \"name\": \"Documento Teste\",
    \"company\": COMPANY_ID,
    \"pdf_url\": \"https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf\",
    \"signers\": [
      {
        \"name\": \"João Silva\",
        \"email\": \"joao@teste.com\"
      }
    ]
  }"
```

**✅ Esperado**: Status 201 com dados do documento criado

## 🔧 Comandos PowerShell Alternativos

Se o curl não estiver disponível, use PowerShell:

### **Testar Backend**
```powershell
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/admin/" -Method Head
    Write-Host "✅ Backend está rodando - Status: $($response.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "❌ Backend não está acessível" -ForegroundColor Red
}
```

### **Fazer Login**
```powershell
$loginData = @{
    username = "admin"
    password = "admin123"
} | ConvertTo-Json

try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/auth/token/" -Method Post -Body $loginData -ContentType "application/json"
    $tokenData = $response.Content | ConvertFrom-Json
    Write-Host "✅ Login realizado - Token: $($tokenData.access.Substring(0,20))..." -ForegroundColor Green
    $global:token = $tokenData.access
} catch {
    Write-Host "❌ Erro no login: $($_.Exception.Message)" -ForegroundColor Red
}
```

### **Listar Empresas**
```powershell
$headers = @{
    Authorization = "Bearer $global:token"
}

try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/companies/" -Method Get -Headers $headers
    $companies = $response.Content | ConvertFrom-Json
    Write-Host "✅ Empresas encontradas: $($companies.Count)" -ForegroundColor Green
    $companies | ForEach-Object { Write-Host "  - $($_.name) (ID: $($_.id))" }
} catch {
    Write-Host "❌ Erro ao listar empresas: $($_.Exception.Message)" -ForegroundColor Red
}
```

## 🐳 Comandos Docker para Diagnóstico

### **Verificar Status dos Containers**
```bash
docker compose -f ops/docker-compose.yml ps
```

### **Ver Logs do Backend**
```bash
docker compose -f ops/docker-compose.yml logs backend --tail=20
```

### **Ver Logs do Banco de Dados**
```bash
docker compose -f ops/docker-compose.yml logs db --tail=20
```

### **Testar Conexão com Banco**
```bash
docker compose -f ops/docker-compose.yml exec backend python test_db_connection.py
```

### **Aplicar Migrações**
```bash
docker compose -f ops/docker-compose.yml exec backend python manage.py migrate
```

### **Criar Superusuário**
```bash
docker compose -f ops/docker-compose.yml exec backend python manage.py createsuperuser
```

### **Criar Empresa Padrão**
```bash
docker compose -f ops/docker-compose.yml exec backend python manage.py setup_company
```

## 🔍 Diagnóstico de Problemas

### **Problema: "Connection refused"**
```bash
# Verificar se containers estão rodando
docker compose -f ops/docker-compose.yml ps

# Se não estiverem, iniciar
docker compose -f ops/docker-compose.yml up -d
```

### **Problema: "401 Unauthorized"**
```bash
# Verificar se usuário existe
docker compose -f ops/docker-compose.yml exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); print('Usuários:', User.objects.all().count())"

# Criar usuário se necessário
docker compose -f ops/docker-compose.yml exec backend python manage.py createsuperuser
```

### **Problema: "400 Bad Request"**
```bash
# Verificar se empresa existe
curl -X GET http://localhost:8000/api/companies/ -H "Authorization: Bearer SEU_TOKEN"

# Se não existir, criar
curl -X POST http://localhost:8000/api/companies/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN" \
  -d "{\"name\": \"Empresa Teste\", \"api_token\": \"82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9\"}"
```

## 📋 Checklist de Verificação

- [ ] ✅ Backend rodando (curl http://localhost:8000/admin/)
- [ ] ✅ Usuário criado (login funciona)
- [ ] ✅ Token JWT válido
- [ ] ✅ Empresa existe
- [ ] ✅ Listagem de documentos funciona
- [ ] ✅ Criação de documento funciona

## 🆘 Solução Rápida (Reset Completo)

Se nada funcionar:

```bash
# 1. Parar tudo
docker compose -f ops/docker-compose.yml down -v

# 2. Reconstruir
docker compose -f ops/docker-compose.yml up --build

# 3. Aguardar (30 segundos)

# 4. Aplicar migrações
docker compose -f ops/docker-compose.yml exec backend python manage.py migrate

# 5. Criar empresa
docker compose -f ops/docker-compose.yml exec backend python manage.py setup_company

# 6. Criar usuário
docker compose -f ops/docker-compose.yml exec backend python manage.py createsuperuser
```

---

**Execute os comandos acima na ordem para diagnosticar e resolver os problemas!**


