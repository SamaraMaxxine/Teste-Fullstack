# Configuração do Token ZapSign

## Token Configurado

O token da API ZapSign já está configurado no projeto:

```
Token: 82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9
URL Base: https://sandbox.api.zapsign.com.br/api/v1
```

## Como Usar

### 1. Com Docker (Recomendado)

O token é configurado automaticamente quando você executa:

```bash
cd ops
docker compose up --build
```

O sistema irá:
1. Iniciar o banco de dados PostgreSQL
2. Executar as migrações Django
3. **Criar automaticamente uma "Empresa Padrão" com o token configurado**
4. Iniciar o servidor backend na porta 8000

### 2. Sem Docker (Manual)

Se você preferir rodar localmente sem Docker:

```bash
# 1. Instalar dependências
cd backend
pip install -r requirements.txt

# 2. Configurar variáveis de ambiente
export ZAPSIGN_API_TOKEN="82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9"
export ZAPSIGN_BASE_URL="https://sandbox.api.zapsign.com.br/api/v1"
export POSTGRES_DB="zapsign"
export POSTGRES_USER="zapsign"
export POSTGRES_PASSWORD="zapsign"
export POSTGRES_HOST="localhost"

# 3. Executar migrações
python manage.py migrate

# 4. Configurar empresa com token
python manage.py setup_company

# 5. Iniciar servidor
python manage.py runserver
```

### 3. Verificar Configuração

Para verificar se o token está configurado corretamente:

```bash
# No container Docker
docker compose exec backend python manage.py setup_company

# Ou localmente
python manage.py setup_company
```

## Como Usar a API

### Criar um Documento

Com a empresa já configurada, você pode criar documentos diretamente:

```bash
# 1. Criar um usuário (se ainda não existe)
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123",
    "email": "admin@example.com"
  }'

# 2. Fazer login e obter token JWT
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'

# 3. Criar documento (use o token JWT obtido no passo anterior)
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_JWT_AQUI" \
  -d '{
    "name": "Contrato de Prestação de Serviços",
    "company": 1,
    "pdf_url": "https://exemplo.com/contrato.pdf",
    "signers": [
      {"name": "João Silva", "email": "joao@exemplo.com"},
      {"name": "Maria Santos", "email": "maria@exemplo.com"}
    ]
  }'
```

### Consultar Status do Documento

```bash
# Substituir {id} pelo ID do documento criado
curl -X GET http://localhost:8000/api/documents/{id}/status/ \
  -H "Authorization: Bearer SEU_TOKEN_JWT_AQUI"
```

### Obter Análise de IA

```bash
curl -X GET http://localhost:8000/api/documents/{id}/analysis/ \
  -H "Authorization: Bearer SEU_TOKEN_JWT_AQUI"
```

### Reanalisar Documento

```bash
curl -X POST http://localhost:8000/api/documents/{id}/reanalisar/ \
  -H "Authorization: Bearer SEU_TOKEN_JWT_AQUI"
```

## Localizações do Token

O token está configurado nos seguintes arquivos:

1. **ops/env.local** - Para desenvolvimento local
2. **ops/docker-compose.yml** - Para ambiente Docker (com fallback)
3. **backend/core/settings.py** - Lê da variável de ambiente

## Múltiplas Empresas

Se você precisar trabalhar com múltiplas empresas/tokens:

1. Crie empresas adicionais via API:

```bash
curl -X POST http://localhost:8000/api/companies/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_JWT_AQUI" \
  -d '{
    "name": "Minha Segunda Empresa",
    "api_token": "outro-token-zapsign-aqui"
  }'
```

2. Ao criar documentos, especifique qual empresa usar pelo ID:

```bash
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_JWT_AQUI" \
  -d '{
    "name": "Novo Documento",
    "company": 2,
    "pdf_url": "https://exemplo.com/doc.pdf"
  }'
```

## Troubleshooting

### Token não está sendo reconhecido

Verifique se o token está configurado corretamente:

```bash
# No Docker
docker compose exec backend env | grep ZAPSIGN

# Localmente
echo $ZAPSIGN_API_TOKEN
```

### Empresa não foi criada

Execute manualmente o comando de setup:

```bash
# No Docker
docker compose exec backend python manage.py setup_company

# Localmente
python manage.py setup_company
```

### Erro ao criar documento na ZapSign

Verifique:
1. Se o token está válido em https://sandbox.app.zapsign.com.br/
2. Se a URL base está correta: `https://sandbox.api.zapsign.com.br/api/v1`
3. Os logs do backend: `docker compose logs backend`

## Testando a Integração

Para testar se a integração está funcionando:

```bash
# No Docker
docker compose exec backend pytest -v

# Localmente
cd backend
pytest -v
```

Os testes verificam:
- Criação de documentos
- Integração com ZapSign (mockado)
- Análise de IA
- Endpoints da API


