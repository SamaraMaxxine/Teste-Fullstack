# 🔍 Verificação Completa - Passo a Passo

## 📋 Checklist de Verificação do Projeto ZapSign

Este guia irá verificar se todos os componentes do projeto estão funcionando corretamente.

---

## 🚀 **PASSO 1: Verificar Ambiente Docker**

### **1.1 Verificar se Docker está rodando**
```bash
docker --version
docker compose --version
```

**✅ Esperado**: Versões do Docker e Docker Compose

### **1.2 Verificar containers**
```bash
cd ops
docker compose ps
```

**✅ Esperado**: Todos os containers com status "Up"
- `zapsign-db-1` (PostgreSQL)
- `zapsign-backend-1` (Django)
- `zapsign-frontend-1` (Angular)
- `zapsign-n8n-1` (n8n)

### **1.3 Se containers não estiverem rodando**
```bash
# Parar tudo
docker compose down -v

# Reconstruir e iniciar
docker compose up --build -d

# Aguardar containers iniciarem (30 segundos)
sleep 30

# Verificar novamente
docker compose ps
```

---

## 🗄️ **PASSO 2: Verificar Banco de Dados**

### **2.1 Testar conexão com PostgreSQL**
```bash
docker compose exec backend python test_db_connection.py
```

**✅ Esperado**:
```
======================================================================
TESTE DE CONEXÃO COM POSTGRESQL
======================================================================

✓ Host: db
✓ Porta: 5432
✓ Database: zapsign
✓ Usuário: zapsign

----------------------------------------------------------------------
Testando conexão com PostgreSQL...
----------------------------------------------------------------------

✓ SUCESSO! Conexão com PostgreSQL estabelecida.
```

### **2.2 Verificar migrações**
```bash
docker compose exec backend python manage.py showmigrations
```

**✅ Esperado**: Todas as migrações marcadas com `[X]`

### **2.3 Se migrações não aplicadas**
```bash
docker compose exec backend python manage.py migrate
```

---

## 👤 **PASSO 3: Verificar Usuários e Empresas**

### **3.1 Criar usuário padrão**
```bash
docker compose exec backend python manage.py createsuperuser
```

**Entrada esperada**:
- Username: `admin`
- Email: `admin@teste.com`
- Password: `admin123`

### **3.2 Criar empresa padrão**
```bash
docker compose exec backend python manage.py setup_company
```

**✅ Esperado**:
```
Empresa 'Empresa Padrão' criada com sucesso!
Token da ZapSign configurado.
```

### **3.3 Verificar empresa criada**
```bash
docker compose exec backend python manage.py shell -c "
from signatures.models import Company
companies = Company.objects.all()
for c in companies:
    print(f'ID: {c.id}, Nome: {c.name}, Token: {c.api_token[:20]}...')
"
```

**✅ Esperado**: Empresa listada com token configurado

---

## 🔗 **PASSO 4: Verificar APIs Backend**

### **4.1 Testar conexão com backend**
```bash
curl -I http://localhost:8000/admin/
```

**✅ Esperado**: Status 200, 302 ou 404

### **4.2 Testar login**
```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

**✅ Esperado**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### **4.3 Testar listagem de empresas**
```bash
# Substitua TOKEN pelo token retornado no passo anterior
curl -X GET http://localhost:8000/api/companies/ \
  -H "Authorization: Bearer TOKEN"
```

**✅ Esperado**:
```json
[
  {
    "id": 1,
    "name": "Empresa Padrão",
    "api_token": "82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9",
    "created_at": "2025-01-19T...",
    "updated_at": "2025-01-19T..."
  }
]
```

### **4.4 Testar listagem de documentos**
```bash
curl -X GET http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer TOKEN"
```

**✅ Esperado**: Lista de documentos (pode estar vazia)

---

## 📄 **PASSO 5: Testar Criação de Documentos**

### **5.1 Criar documento de teste**
```bash
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{
    "name": "Documento Teste Verificação",
    "company": 1,
    "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
    "signers": [
      {
        "name": "João Teste",
        "email": "joao@teste.com"
      },
      {
        "name": "Maria Teste",
        "email": "maria@teste.com"
      }
    ]
  }'
```

**✅ Esperado**:
```json
{
  "id": 1,
  "name": "Documento Teste Verificação",
  "company": 1,
  "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
  "status": "created",
  "open_id": "abc123...",
  "token": "xyz789...",
  "signers": [
    {
      "id": 1,
      "name": "João Teste",
      "email": "joao@teste.com",
      "status": "pending"
    },
    {
      "id": 2,
      "name": "Maria Teste",
      "email": "maria@teste.com",
      "status": "pending"
    }
  ],
  "created_at": "2025-01-19T...",
  "updated_at": "2025-01-19T..."
}
```

### **5.2 Aguardar análise de IA (10-15 segundos)**
```bash
sleep 15
```

### **5.3 Verificar análise de IA**
```bash
curl -X GET http://localhost:8000/api/documents/1/analysis/ \
  -H "Authorization: Bearer TOKEN"
```

**✅ Esperado**:
```json
{
  "summary": "Resumo automático do documento...",
  "missing_topics": [
    "Cláusula de rescisão",
    "Cláusula de confidencialidade"
  ],
  "insights": [
    "Documento contém informações financeiras sensíveis",
    "Recomenda-se revisão jurídica antes da assinatura"
  ],
  "completed_at": "2025-01-19T..."
}
```

---

## 🌐 **PASSO 6: Verificar Frontend Angular**

### **6.1 Acessar frontend**
Abra o navegador e acesse: `http://localhost:4200`

**✅ Esperado**: Página de login do ZapSign

### **6.2 Fazer login no frontend**
- **Usuário**: `admin`
- **Senha**: `admin123`

**✅ Esperado**: Redirecionamento para página de documentos

### **6.3 Verificar navegação**
- Clique em "Documentos" → Deve mostrar lista de documentos
- Clique em "Empresas" → Deve mostrar lista de empresas
- Clique em "Signatários" → Deve mostrar lista de signatários

**✅ Esperado**: Navegação fluida sem reload de página

### **6.4 Testar criação de documento no frontend**
1. Clique em "Novo Documento"
2. Preencha os campos:
   - Nome: "Teste Frontend"
   - Empresa: Selecione a empresa
   - PDF URL: `https://example.com/test.pdf`
   - Signatários: Adicione pelo menos um
3. Clique em "Criar"

**✅ Esperado**: Documento criado com sucesso e redirecionamento

### **6.5 Verificar análise de IA no frontend**
1. Clique no documento criado
2. Vá para a aba "Análise de IA"

**✅ Esperado**: Resumo, tópicos faltantes e insights exibidos

---

## 🤖 **PASSO 7: Verificar Integração ZapSign**

### **7.1 Verificar logs de integração**
```bash
docker compose logs backend | grep -i "zapsign"
```

**✅ Esperado**: Logs de criação de documento na ZapSign

### **7.2 Verificar status do documento**
```bash
curl -X GET http://localhost:8000/api/documents/1/status/ \
  -H "Authorization: Bearer TOKEN"
```

**✅ Esperado**: Status do documento na ZapSign

---

## 🔄 **PASSO 8: Verificar n8n**

### **8.1 Acessar n8n**
Abra o navegador e acesse: `http://localhost:5678`

**Credenciais**:
- **Usuário**: `admin`
- **Senha**: `admin123`

**✅ Esperado**: Interface do n8n carregada

### **8.2 Verificar se n8n está funcionando**
- Crie um workflow simples
- Teste uma conexão HTTP para `http://backend:8000/api/companies/`

**✅ Esperado**: n8n consegue acessar as APIs do backend

---

## 🧪 **PASSO 9: Executar Testes Automatizados**

### **9.1 Testes do Backend**
```bash
docker compose exec backend python -m pytest signatures/tests/ -v
```

**✅ Esperado**: Todos os testes passando

### **9.2 Testes do Frontend**
```bash
docker compose exec frontend npm test -- --watchAll=false
```

**✅ Esperado**: Testes passando (se houver)

---

## 📊 **PASSO 10: Verificação Final**

### **10.1 Script de teste automatizado**
```bash
python teste_simples.py
```

**✅ Esperado**:
```
🧪 Testando API...
✅ Backend está rodando
✅ Login funcionando
✅ Empresas: 1 encontradas
✅ Documentos: 1 encontrados
✅ Criação de documento funcionando
```

### **10.2 Verificar logs gerais**
```bash
docker compose logs --tail=20
```

**✅ Esperado**: Logs sem erros críticos

---

## 🚨 **Soluções para Problemas Comuns**

### **Problema: Containers não iniciam**
```bash
# Verificar portas em uso
netstat -ano | findstr :8000
netstat -ano | findstr :4200
netstat -ano | findstr :5432

# Parar processos se necessário
docker compose down -v
docker system prune -f
docker compose up --build
```

### **Problema: Erro de banco de dados**
```bash
# Resetar banco
docker compose down -v
docker compose up --build
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py setup_company
```

### **Problema: Frontend não carrega**
```bash
# Verificar logs do frontend
docker compose logs frontend

# Reconstruir frontend
docker compose up --build frontend
```

### **Problema: APIs não respondem**
```bash
# Verificar logs do backend
docker compose logs backend

# Testar conectividade
docker compose exec backend curl http://localhost:8000/admin/
```

---

## ✅ **Checklist Final de Verificação**

- [ ] ✅ Docker containers rodando
- [ ] ✅ PostgreSQL conectado
- [ ] ✅ Migrações aplicadas
- [ ] ✅ Usuário criado
- [ ] ✅ Empresa criada
- [ ] ✅ Backend respondendo
- [ ] ✅ Login funcionando
- [ ] ✅ APIs CRUD funcionando
- [ ] ✅ Criação de documento funcionando
- [ ] ✅ Análise de IA funcionando
- [ ] ✅ Frontend carregando
- [ ] ✅ Login frontend funcionando
- [ ] ✅ Navegação fluida
- [ ] ✅ Criação de documento no frontend
- [ ] ✅ Integração ZapSign funcionando
- [ ] ✅ n8n acessível
- [ ] ✅ Testes passando
- [ ] ✅ Logs sem erros críticos

---

## 🎉 **Resultado Esperado**

Se todos os passos foram executados com sucesso, você deve ter:

1. **Sistema completo funcionando**
2. **Frontend acessível em http://localhost:4200**
3. **Backend acessível em http://localhost:8000**
4. **n8n acessível em http://localhost:5678**
5. **Documentos sendo criados e analisados**
6. **Integração ZapSign funcionando**
7. **Testes passando**

**🎯 O projeto está 100% funcional e pronto para uso!**


