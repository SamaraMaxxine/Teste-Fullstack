# ✅ Token ZapSign Configurado com Sucesso!

## 📌 Resumo da Configuração

O token da API ZapSign foi configurado em todo o projeto e está pronto para uso imediato.

### Token Configurado
```
82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9
```

### URL da API
```
https://sandbox.api.zapsign.com.br/api/v1
```

## 🎯 O Que Foi Configurado

### 1. **Variáveis de Ambiente**
   - ✅ `ops/env.local` - Token adicionado para desenvolvimento local
   - ✅ `ops/env.example` - Template atualizado com placeholder
   - ✅ `backend/core/settings.py` - Configuração para ler a variável `ZAPSIGN_API_TOKEN`

### 2. **Docker Compose**
   - ✅ `ops/docker-compose.yml` - Token configurado nas variáveis de ambiente do container
   - ✅ Fallback automático caso a variável não seja definida

### 3. **Inicialização Automática**
   - ✅ Comando Django criado: `python manage.py setup_company`
   - ✅ Dockerfile atualizado para executar o comando automaticamente
   - ✅ Empresa padrão criada automaticamente no primeiro start

### 4. **Scripts de Teste**
   - ✅ `backend/test_zapsign_connection.py` - Script para testar a conexão
   - ✅ Testa autenticação e listagem de documentos

### 5. **Documentação**
   - ✅ `backend/CONFIGURACAO_ZAPSIGN.md` - Guia completo de configuração
   - ✅ `README.md` - Atualizado com informações do token
   - ✅ Este arquivo - Resumo da configuração

## 🚀 Como Usar Agora

### Opção 1: Docker (Recomendado)

```bash
# 1. Iniciar o projeto
cd ops
docker compose up --build

# 2. Testar a conexão (em outro terminal)
docker compose exec backend python test_zapsign_connection.py

# 3. Verificar empresa criada
docker compose exec backend python manage.py setup_company
```

### Opção 2: Local (Sem Docker)

```bash
# 1. Instalar dependências
cd backend
pip install -r requirements.txt

# 2. Configurar variáveis (o token já está em env.local)
export ZAPSIGN_API_TOKEN="82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9"
export ZAPSIGN_BASE_URL="https://sandbox.api.zapsign.com.br/api/v1"

# 3. Executar migrações
python manage.py migrate

# 4. Criar empresa com token
python manage.py setup_company

# 5. Testar conexão
python test_zapsign_connection.py

# 6. Iniciar servidor
python manage.py runserver
```

## 📝 Testando a Integração

### 1. Testar Conexão com API

```bash
# No Docker
docker compose exec backend python test_zapsign_connection.py

# Local
cd backend
python test_zapsign_connection.py
```

**Saída esperada:**
```
======================================================================
TESTE DE CONEXÃO COM API ZAPSIGN
======================================================================

✓ URL Base: https://sandbox.api.zapsign.com.br/api/v1
✓ Token: 82f65ffa-34b7-4041...1bf4beb32ac9

----------------------------------------------------------------------
Testando conexão com a API ZapSign...
----------------------------------------------------------------------

Endpoint: GET https://sandbox.api.zapsign.com.br/api/v1/docs/
Status Code: 200

✓ SUCESSO! Conexão com API ZapSign estabelecida.
```

### 2. Criar um Documento via API

```bash
# 1. Criar usuário (se ainda não existe)
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123",
    "email": "admin@example.com"
  }'

# 2. Fazer login
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'

# 3. Criar documento (use o token JWT retornado)
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_JWT" \
  -d '{
    "name": "Contrato Teste",
    "company": 1,
    "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
    "signers": [
      {"name": "João Silva", "email": "joao@teste.com"},
      {"name": "Maria Santos", "email": "maria@teste.com"}
    ]
  }'
```

**Resposta esperada:**
```json
{
  "id": 1,
  "name": "Contrato Teste",
  "company": 1,
  "status": "created",
  "open_id": "abc123...",
  "token": "token123...",
  "signers": [
    {"name": "João Silva", "email": "joao@teste.com"},
    {"name": "Maria Santos", "email": "maria@teste.com"}
  ]
}
```

### 3. Consultar Status do Documento

```bash
curl -X GET http://localhost:8000/api/documents/1/status/ \
  -H "Authorization: Bearer SEU_TOKEN_JWT"
```

## 🔍 Verificação da Configuração

### Verificar Token no Ambiente

```bash
# No Docker
docker compose exec backend env | grep ZAPSIGN

# Local (Linux/Mac)
echo $ZAPSIGN_API_TOKEN

# Local (Windows PowerShell)
$env:ZAPSIGN_API_TOKEN
```

### Verificar Empresa Criada

```bash
# No Docker
docker compose exec backend python manage.py shell

# No shell Python:
>>> from signatures.models import Company
>>> Company.objects.all()
>>> company = Company.objects.first()
>>> print(f"Nome: {company.name}")
>>> print(f"Token: {company.api_token[:20]}...")
```

## 📂 Arquivos Modificados

1. **backend/core/settings.py** - Adicionada variável `ZAPSIGN_API_TOKEN`
2. **ops/env.local** - Token configurado
3. **ops/env.example** - Template atualizado
4. **ops/docker-compose.yml** - Variável de ambiente adicionada
5. **backend/Dockerfile** - Comando setup_company adicionado
6. **backend/signatures/management/commands/setup_company.py** - Novo comando
7. **backend/test_zapsign_connection.py** - Script de teste
8. **backend/CONFIGURACAO_ZAPSIGN.md** - Documentação detalhada
9. **README.md** - Atualizado com informações do token

## ✨ Próximos Passos

1. **Iniciar o projeto**: `cd ops && docker compose up --build`
2. **Criar um usuário**: Via admin Django ou API
3. **Criar documentos**: Via API ou frontend
4. **Monitorar**: Verificar logs com `docker compose logs backend`

## 🆘 Troubleshooting

### Problema: "Token ZapSign não configurado"
**Solução**: Execute `python manage.py setup_company` para criar a empresa

### Problema: "Erro 401 ao criar documento"
**Solução**: Verifique se o token está correto e válido no painel ZapSign

### Problema: "Empresa não encontrada"
**Solução**: Certifique-se de que a empresa com ID 1 existe no banco

### Problema: Container não inicia
**Solução**: 
```bash
cd ops
docker compose down -v
docker compose up --build
```

## 📞 Suporte

Para mais informações:
- Documentação completa: `backend/CONFIGURACAO_ZAPSIGN.md`
- API ZapSign: https://docs.zapsign.com.br/
- Painel Sandbox: https://sandbox.app.zapsign.com.br/

---

**Status**: ✅ **CONFIGURADO E PRONTO PARA USO!**




