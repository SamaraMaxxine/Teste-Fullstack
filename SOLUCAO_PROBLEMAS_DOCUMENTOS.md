# 🔧 Solução para Problemas com Documentos

## 🚨 Problemas Identificados

Você está enfrentando problemas tanto na **criação** quanto na **listagem** de documentos. Vamos resolver isso passo a passo.

## 🔍 Diagnóstico Passo a Passo

### **Passo 1: Verificar se o Backend está Rodando**

```bash
# Verificar containers
docker compose -f ops/docker-compose.yml ps

# Verificar logs do backend
docker compose -f ops/docker-compose.yml logs backend --tail=20
```

**✅ Esperado**: Todos os containers devem estar com status "Up"

### **Passo 2: Verificar Conexão com Banco de Dados**

```bash
# Testar conexão com PostgreSQL
docker compose -f ops/docker-compose.yml exec backend python test_db_connection.py
```

**✅ Esperado**: "SUCESSO! Conexão com PostgreSQL estabelecida"

### **Passo 3: Verificar Migrações**

```bash
# Aplicar migrações
docker compose -f ops/docker-compose.yml exec backend python manage.py migrate

# Verificar status das migrações
docker compose -f ops/docker-compose.yml exec backend python manage.py showmigrations
```

**✅ Esperado**: Todas as migrações devem estar aplicadas

### **Passo 4: Criar Usuário e Empresa**

```bash
# Criar superusuário (se necessário)
docker compose -f ops/docker-compose.yml exec backend python manage.py createsuperuser

# Criar empresa padrão
docker compose -f ops/docker-compose.yml exec backend python manage.py setup_company
```

**✅ Esperado**: Empresa criada com sucesso

### **Passo 5: Testar API Diretamente**

```bash
# Testar endpoint de empresas
curl -X GET http://localhost:8000/api/companies/ \
  -H "Authorization: Bearer SEU_TOKEN"

# Testar endpoint de documentos
curl -X GET http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer SEU_TOKEN"
```

## 🛠️ Soluções para Problemas Comuns

### **Problema 1: "Connection refused" ou Backend não acessível**

**Causa**: Backend não está rodando

**Solução**:
```bash
# Parar tudo
docker compose -f ops/docker-compose.yml down -v

# Reconstruir e iniciar
docker compose -f ops/docker-compose.yml up --build

# Aguardar containers iniciarem
docker compose -f ops/docker-compose.yml ps
```

### **Problema 2: "relation does not exist" ou Erro de migrações**

**Causa**: Migrações não foram aplicadas

**Solução**:
```bash
# Aplicar migrações
docker compose -f ops/docker-compose.yml exec backend python manage.py migrate

# Se houver erro, resetar banco
docker compose -f ops/docker-compose.yml down -v
docker compose -f ops/docker-compose.yml up --build
```

### **Problema 3: "401 Unauthorized" ou Erro de autenticação**

**Causa**: Token JWT inválido ou expirado

**Solução**:
```bash
# Criar usuário via API
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123",
    "email": "admin@teste.com"
  }'

# Fazer login
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

### **Problema 4: "400 Bad Request" ao criar documento**

**Causa**: Dados inválidos ou empresa não existe

**Solução**:
```bash
# Verificar se empresa existe
curl -X GET http://localhost:8000/api/companies/ \
  -H "Authorization: Bearer SEU_TOKEN"

# Se não existir, criar empresa
curl -X POST http://localhost:8000/api/companies/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN" \
  -d '{
    "name": "Empresa Teste",
    "api_token": "82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9"
  }'
```

### **Problema 5: Frontend não consegue acessar API**

**Causa**: CORS ou problema de rede

**Solução**:
1. Verificar se backend está em http://localhost:8000
2. Verificar se frontend está em http://localhost:4200
3. Verificar console do navegador (F12) para erros
4. Verificar se token JWT está sendo enviado

## 🧪 Script de Teste Automatizado

Crie um arquivo `teste_api.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def test_complete_flow():
    print("🧪 Testando fluxo completo...")
    
    # 1. Login
    login_data = {"username": "admin", "password": "admin123"}
    login_response = requests.post(f"{API_URL}/auth/token/", json=login_data)
    
    if login_response.status_code != 200:
        print("❌ Erro no login")
        return False
    
    token = login_response.json()["access"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. Listar empresas
    companies_response = requests.get(f"{API_URL}/companies/", headers=headers)
    if companies_response.status_code != 200:
        print("❌ Erro ao listar empresas")
        return False
    
    companies = companies_response.json()
    if not companies:
        print("❌ Nenhuma empresa encontrada")
        return False
    
    company_id = companies[0]["id"]
    print(f"✅ Empresa encontrada: {company_id}")
    
    # 3. Listar documentos
    docs_response = requests.get(f"{API_URL}/documents/", headers=headers)
    if docs_response.status_code != 200:
        print("❌ Erro ao listar documentos")
        return False
    
    print("✅ Listagem de documentos funcionando")
    
    # 4. Criar documento
    doc_data = {
        "name": "Teste",
        "company": company_id,
        "pdf_url": "https://example.com/test.pdf",
        "signers": [{"name": "Teste", "email": "teste@teste.com"}]
    }
    
    create_response = requests.post(f"{API_URL}/documents/", json=doc_data, headers=headers)
    if create_response.status_code != 201:
        print(f"❌ Erro ao criar documento: {create_response.status_code}")
        print(create_response.text)
        return False
    
    print("✅ Criação de documento funcionando")
    return True

if __name__ == "__main__":
    if test_complete_flow():
        print("🎉 Todos os testes passaram!")
    else:
        print("❌ Alguns testes falharam")
```

Execute:
```bash
python teste_api.py
```

## 🔧 Solução Rápida (Reset Completo)

Se nada funcionar, faça um reset completo:

```bash
# 1. Parar tudo e remover volumes
docker compose -f ops/docker-compose.yml down -v

# 2. Limpar sistema Docker
docker system prune -f

# 3. Reconstruir tudo
docker compose -f ops/docker-compose.yml up --build

# 4. Aguardar containers iniciarem
sleep 30

# 5. Aplicar migrações
docker compose -f ops/docker-compose.yml exec backend python manage.py migrate

# 6. Criar empresa padrão
docker compose -f ops/docker-compose.yml exec backend python manage.py setup_company

# 7. Criar usuário
docker compose -f ops/docker-compose.yml exec backend python manage.py createsuperuser
```

## 📋 Checklist de Verificação

- [ ] ✅ Backend rodando na porta 8000
- [ ] ✅ Frontend rodando na porta 4200
- [ ] ✅ PostgreSQL conectado
- [ ] ✅ Migrações aplicadas
- [ ] ✅ Empresa criada
- [ ] ✅ Usuário criado
- [ ] ✅ Token JWT válido
- [ ] ✅ CORS configurado
- [ ] ✅ API endpoints funcionando

## 🆘 Se Ainda Houver Problemas

1. **Verificar logs detalhados**:
   ```bash
   docker compose -f ops/docker-compose.yml logs -f
   ```

2. **Verificar console do navegador** (F12)

3. **Testar endpoints individualmente** com curl

4. **Verificar se portas estão livres**:
   ```bash
   netstat -ano | findstr :8000
   netstat -ano | findstr :4200
   ```

---

**Status**: 🔧 **SOLUÇÕES DISPONÍVEIS - SIGA OS PASSOS ACIMA**


