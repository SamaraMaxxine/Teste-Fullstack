# ZapSign Challenge – Módulo de Gestão de Documentos

Este projeto implementa um sistema completo de gestão de documentos com integração à ZapSign, análise de IA e interface moderna em Angular.

## 🚀 Funcionalidades

- **CRUD Completo**: Criação, listagem, edição e exclusão de documentos, empresas e signatários
- **Integração ZapSign**: Envio automático de documentos para a API da ZapSign
- **Análise de IA**: Análise inteligente de conteúdo usando OpenAI GPT
- **Interface Moderna**: Frontend Angular com Material Design
- **Autenticação JWT**: Sistema de autenticação seguro
- **API RESTful**: Endpoints autenticados para integrações externas
- **Automações n8n**: Integração com n8n para workflows automatizados
- **Testes Automatizados**: Cobertura de testes para backend e frontend

## 🏗️ Arquitetura

- **Backend**: Django + DRF com PostgreSQL 15
- **Frontend**: Angular 18 com Material Design
- **Banco de Dados**: PostgreSQL 15 (Docker ou Local)
- **IA**: OpenAI GPT para análise de documentos
- **Integração**: ZapSign API (sandbox)
- **Automação**: n8n para workflows
- **Containerização**: Docker + Docker Compose

## 📋 Pré-requisitos

- Docker e Docker Compose
- Conta no sandbox da ZapSign (https://sandbox.app.zapsign.com.br/)
- Chave da API OpenAI (opcional, para análise de IA)

## 🛠️ Instalação e Configuração

### 1. Clone o repositório
```bash
git clone <repository-url>
cd zapsign-challenge
```

### 2. Configure as variáveis de ambiente (OPCIONAL)

**⚠️ ATENÇÃO: O projeto JÁ VEM com um token ZapSign PRÉ-CONFIGURADO!**

O token da API ZapSign já está configurado e pronto para uso:
```
Token: 82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9
```

Se você quiser usar seu próprio token:

```bash
cd ops
cp env.example .env
```

Edite o arquivo `.env`:
```env
# Django Configuration
DJANGO_SECRET_KEY=your-secret-key-here
DEBUG=1

# Database Configuration
POSTGRES_DB=zapsign
POSTGRES_USER=zapsign
POSTGRES_PASSWORD=zapsign

# ZapSign Configuration
ZAPSIGN_BASE_URL=https://sandbox.api.zapsign.com.br/api/v1
ZAPSIGN_API_TOKEN=seu-token-aqui

# OpenAI Configuration (opcional)
OPENAI_API_KEY=your-openai-api-key-here
```

### 3. Execute a configuração inicial

#### Com Docker (Recomendado)
```bash
cd ops
docker compose up --build
```

Este comando irá:
- ✅ Construir todas as imagens Docker
- ✅ Iniciar PostgreSQL 15 automaticamente
- ✅ Iniciar backend, frontend e n8n
- ✅ Executar migrações do banco de dados
- ✅ Criar empresa padrão com token ZapSign
- ✅ Configurar o ambiente completo

#### Sem Docker (PostgreSQL Local)

Se preferir usar PostgreSQL instalado localmente, veja o guia completo: **[CONFIGURACAO_POSTGRESQL.md](CONFIGURACAO_POSTGRESQL.md)**

```bash
# 1. Instalar PostgreSQL 15+
# 2. Criar banco e usuário
psql -U postgres -c "CREATE DATABASE zapsign;"
psql -U postgres -c "CREATE USER zapsign WITH PASSWORD 'zapsign';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE zapsign TO zapsign;"

# 3. Configurar e iniciar
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_company
python manage.py runserver
```

### 4. Acesse as aplicações

- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:8000
- **Admin Django**: http://localhost:8000/admin
- **n8n**: http://localhost:5678 (admin/admin123)
- **PostgreSQL**: localhost:5432 (zapsign/zapsign)

### 5. Testar conexões

```bash
# Testar conexão PostgreSQL
docker compose exec backend python test_db_connection.py

# Testar conexão ZapSign
docker compose exec backend python test_zapsign_connection.py
```

## 🔧 Comandos Úteis

### Docker Compose

```bash
# Iniciar todos os serviços
docker compose up

# Iniciar em background
docker compose up -d

# Parar serviços
docker compose down

# Parar e remover volumes (CUIDADO: apaga dados do banco!)
docker compose down -v

# Ver logs
docker compose logs -f

# Ver logs de um serviço específico
docker compose logs -f backend
docker compose logs -f db

# Reiniciar serviço
docker compose restart backend
```

### Banco de Dados (PostgreSQL)

```bash
# Testar conexão com PostgreSQL
docker compose exec backend python test_db_connection.py

# Acessar shell do PostgreSQL
docker compose exec db psql -U zapsign -d zapsign

# Executar migrações
docker compose exec backend python manage.py migrate

# Criar migrações
docker compose exec backend python manage.py makemigrations

# Ver status das migrações
docker compose exec backend python manage.py showmigrations

# Backup do banco
docker compose exec db pg_dump -U zapsign zapsign > backup.sql

# Restaurar backup
docker compose exec -T db psql -U zapsign zapsign < backup.sql

# Resetar banco (CUIDADO: apaga todos os dados!)
docker compose down -v
docker compose up --build
```

### Django

```bash
# Criar superusuário
docker compose exec backend python manage.py createsuperuser

# Configurar empresa com token ZapSign
docker compose exec backend python manage.py setup_company

# Shell Django
docker compose exec backend python manage.py shell

# Coletar arquivos estáticos
docker compose exec backend python manage.py collectstatic --noinput
```

### Testes

```bash
# Executar todos os testes
docker compose exec backend pytest -v

# Testar API ZapSign
docker compose exec backend python test_zapsign_connection.py

# Testar PostgreSQL
docker compose exec backend python test_db_connection.py

# Testes com cobertura
docker compose exec backend pytest --cov=signatures
```

## 📚 Como Usar

### 1. Configurar Empresa

**✅ Uma empresa padrão com o token ZapSign JÁ É CRIADA AUTOMATICAMENTE!**

Quando você inicia o projeto pela primeira vez, o sistema automaticamente:
- Cria uma empresa chamada "Empresa Padrão"
- Configura o token ZapSign pré-configurado
- Está pronto para criar documentos imediatamente!

Se você quiser criar empresas adicionais:
1. Acesse o admin Django em http://localhost:8000/admin
2. Crie uma nova empresa e configure seu próprio `api_token` da ZapSign
3. Tokens podem ser obtidos no painel da ZapSign sandbox

Para verificar a configuração:
```bash
# No Docker
docker compose exec backend python manage.py setup_company

# Ou use o script de teste
docker compose exec backend python test_zapsign_connection.py
```

### 2. Criar Documento
1. Acesse o frontend em http://localhost:4200
2. Faça login (crie um usuário via admin Django)
3. Navegue para "Documentos" → "Novo Documento"
4. Preencha os dados do documento e signatários
5. O documento será enviado automaticamente para a ZapSign

### 3. Análise de IA
- A análise é executada automaticamente após a criação do documento
- Para reanalisar, clique no botão "Reanalisar" na lista de documentos
- Os resultados aparecem na aba "Análise de IA" nos detalhes do documento

### 4. Integração com n8n
- Acesse n8n em http://localhost:5678
- Crie workflows usando webhooks para os endpoints da API
- Endpoints disponíveis em http://localhost:8000/api/

## 🔌 API Endpoints

### Autenticação
- `POST /api/auth/token/` - Login
- `POST /api/auth/token/refresh/` - Renovar token

### Documentos
- `GET /api/documents/` - Listar documentos
- `POST /api/documents/` - Criar documento
- `GET /api/documents/{id}/` - Detalhes do documento
- `PUT /api/documents/{id}/` - Atualizar documento
- `DELETE /api/documents/{id}/` - Excluir documento
- `POST /api/documents/{id}/reanalisar/` - Reanalisar com IA
- `GET /api/documents/{id}/analysis/` - Obter análise
- `GET /api/documents/{id}/status/` - Status na ZapSign

### Empresas
- `GET /api/companies/` - Listar empresas
- `POST /api/companies/` - Criar empresa
- `GET /api/companies/{id}/` - Detalhes da empresa
- `PUT /api/companies/{id}/` - Atualizar empresa
- `DELETE /api/companies/{id}/` - Excluir empresa

### Signatários
- `GET /api/signers/` - Listar signatários
- `POST /api/signers/` - Criar signatário
- `GET /api/signers/{id}/` - Detalhes do signatário
- `PUT /api/signers/{id}/` - Atualizar signatário
- `DELETE /api/signers/{id}/` - Excluir signatário

## 🧪 Testes

### Backend
```bash
make test
```

### Frontend
```bash
make test-frontend
```

## 🔒 Segurança

- Autenticação JWT obrigatória para todas as rotas
- CORS configurado para desenvolvimento
- Validação de dados nos serializers
- Sanitização de inputs
- Headers de segurança configurados

## 📊 Monitoramento

- Logs estruturados com diferentes níveis
- Health checks para banco de dados
- Métricas de performance
- Tratamento de erros centralizado

## 🚀 Deploy em Produção

1. Configure variáveis de ambiente de produção
2. Use um banco de dados PostgreSQL externo
3. Configure HTTPS e certificados SSL
4. Use um servidor web (Nginx) para servir arquivos estáticos
5. Configure backup automático do banco de dados
6. Monitore logs e métricas

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo `LICENSE` para mais detalhes.

## 🚨 Problemas Comuns

### Erro: ModuleNotFoundError: No module named 'rest_framework_simplejwt'

**Solução rápida:**
```bash
cd ops
docker compose down
docker compose up --build
```

**Documentação completa:** [SOLUCAO_ERRO_DEPENDENCIAS.md](SOLUCAO_ERRO_DEPENDENCIAS.md)

### Erro: Frontend não carrega ou "This site can't be reached"

**Solução rápida:**
```bash
cd ops
docker compose up --build frontend
```

**Diagnóstico:**
```bash
cd frontend
python diagnose_frontend.py
```

**Documentação completa:** [SOLUCAO_ERRO_FRONTEND.md](SOLUCAO_ERRO_FRONTEND.md)

### Erro: "relation signatures_company does not exist"

**Solução rápida:**
```bash
cd ops
docker compose down
docker compose up --build
```

**Documentação completa:** [SOLUCAO_ERRO_MIGRACOES.md](SOLUCAO_ERRO_MIGRACOES.md)

### Erro: Frontend com erros de compilação Angular

**Solução rápida:**
```bash
cd ops
docker compose up --build frontend
```

**Documentação completa:** [SOLUCAO_ERRO_FRONTEND_COMPILACAO.md](SOLUCAO_ERRO_FRONTEND_COMPILACAO.md)

### Outros Problemas

Veja o guia completo: **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)**

## 📞 Suporte

Para dúvidas ou problemas:
- Consulte [TROUBLESHOOTING.md](TROUBLESHOOTING.md) primeiro
- Abra uma issue no GitHub
- Consulte a documentação da API
- Verifique os logs com `docker compose logs`
