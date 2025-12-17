# 🚀 Início Rápido - ZapSign Challenge

Guia rápido para começar a usar o projeto em **5 minutos**!

## ⚡ Setup Super Rápido (Docker)

```bash
# 1. Clonar o repositório
git clone <repository-url>
cd zapsign-challenge

# 2. Iniciar tudo com Docker
cd ops
docker compose up --build
```

**Pronto! 🎉** Tudo está funcionando:
- ✅ PostgreSQL rodando na porta 5432
- ✅ Backend Django na porta 8000
- ✅ Frontend Angular na porta 4200
- ✅ n8n na porta 5678
- ✅ Token ZapSign configurado
- ✅ Empresa padrão criada automaticamente

## 🌐 Acessar as Aplicações

| Serviço | URL | Credenciais |
|---------|-----|-------------|
| **Frontend** | http://localhost:4200 | Criar usuário primeiro |
| **Backend API** | http://localhost:8000/api/ | Token JWT |
| **Admin Django** | http://localhost:8000/admin | Criar superusuário |
| **n8n** | http://localhost:5678 | admin / admin123 |
| **PostgreSQL** | localhost:5432 | zapsign / zapsign |

## 👤 Criar Primeiro Usuário

```bash
# Criar superusuário
docker compose exec backend python manage.py createsuperuser

# Seguir o prompt:
# Username: admin
# Email: admin@example.com
# Password: admin123
# Password (again): admin123
```

## 📝 Criar Primeiro Documento

### Opção 1: Via API (cURL)

```bash
# 1. Fazer login
curl -X POST http://localhost:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'

# Copie o 'access' token da resposta

# 2. Criar documento
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer SEU_TOKEN_AQUI" \
  -d '{
    "name": "Meu Primeiro Contrato",
    "company": 1,
    "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
    "signers": [
      {"name": "João Silva", "email": "joao@teste.com"},
      {"name": "Maria Santos", "email": "maria@teste.com"}
    ]
  }'
```

### Opção 2: Via Frontend

1. Acesse http://localhost:4200
2. Faça login com suas credenciais
3. Clique em "Documentos" → "Novo Documento"
4. Preencha o formulário
5. O documento será enviado automaticamente para ZapSign!

### Opção 3: Via Admin Django

1. Acesse http://localhost:8000/admin
2. Faça login com superusuário
3. Navegue para "Documents" → "Add"
4. Preencha os campos
5. Salve

## 🧪 Testar Conexões

```bash
# Testar PostgreSQL
docker compose exec backend python test_db_connection.py

# Testar ZapSign
docker compose exec backend python test_zapsign_connection.py
```

## 📊 Ver Dados no Banco

```bash
# Acessar PostgreSQL
docker compose exec db psql -U zapsign -d zapsign

# Comandos úteis no psql:
\dt                                    # Listar tabelas
\d signatures_company                  # Descrever tabela
SELECT * FROM signatures_company;      # Ver empresas
SELECT * FROM signatures_document;     # Ver documentos
\q                                     # Sair
```

## 🔍 Ver Logs

```bash
# Todos os logs
docker compose logs -f

# Apenas backend
docker compose logs -f backend

# Apenas banco
docker compose logs -f db
```

## 🛑 Parar Tudo

```bash
# Parar serviços
docker compose down

# Parar e remover dados (CUIDADO!)
docker compose down -v
```

## 📚 Estrutura do Projeto

```
zapsign-challenge/
├── backend/               # Django + DRF
│   ├── core/             # Configurações
│   ├── signatures/       # App principal
│   │   ├── models.py     # Company, Document, Signer
│   │   ├── views.py      # API endpoints
│   │   ├── serializers.py
│   │   └── services/     # ZapSign e IA
│   ├── manage.py
│   └── requirements.txt
├── frontend/             # Angular
│   └── src/
│       └── app/
├── ops/                  # Docker e configs
│   ├── docker-compose.yml
│   ├── env.local
│   └── env.example
└── docs/
```

## 🔑 Configurações Importantes

### Token ZapSign
```
✅ JÁ CONFIGURADO!
Token: 82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9
```

### PostgreSQL
```
✅ JÁ CONFIGURADO!
Host: localhost
Port: 5432
Database: zapsign
User: zapsign
Password: zapsign
```

### Empresa Padrão
```
✅ CRIADA AUTOMATICAMENTE!
Nome: Empresa Padrão
Token ZapSign: Configurado
ID: 1
```

## 🎯 Fluxo de Uso

```
1. Criar Documento via API/Frontend
   ↓
2. Sistema envia para ZapSign automaticamente
   ↓
3. ZapSign retorna open_id, token, status
   ↓
4. Sistema salva no banco PostgreSQL
   ↓
5. IA analisa documento automaticamente
   ↓
6. Análise disponível no endpoint /analysis/
```

## 📖 Endpoints Principais

### Autenticação
- `POST /api/token/` - Login
- `POST /api/token/refresh/` - Renovar token

### Documentos
- `GET /api/documents/` - Listar
- `POST /api/documents/` - Criar (integra com ZapSign)
- `GET /api/documents/{id}/` - Detalhes
- `GET /api/documents/{id}/status/` - Status na ZapSign
- `POST /api/documents/{id}/reanalisar/` - Reanalisar com IA
- `GET /api/documents/{id}/analysis/` - Ver análise

### Empresas
- `GET /api/companies/` - Listar
- `POST /api/companies/` - Criar

### Signatários
- `GET /api/signers/` - Listar
- `POST /api/signers/` - Criar

## 🆘 Problemas Comuns

### Porta já em uso
```bash
# Verificar qual processo está usando a porta
netstat -ano | findstr :8000   # Windows
lsof -i :8000                  # Linux/Mac

# Ou usar portas diferentes em docker-compose.yml
```

### Banco de dados não inicia
```bash
# Remover volumes e reiniciar
docker compose down -v
docker compose up --build
```

### Token ZapSign inválido
```bash
# Verificar token configurado
docker compose exec backend env | grep ZAPSIGN

# Reconfigurar empresa
docker compose exec backend python manage.py setup_company
```

### Migrações não aplicadas
```bash
# Executar migrações manualmente
docker compose exec backend python manage.py migrate
```

## 📞 Documentação Completa

Para informações mais detalhadas:

- **[README.md](README.md)** - Documentação completa do projeto
- **[CONFIGURACAO_POSTGRESQL.md](CONFIGURACAO_POSTGRESQL.md)** - Guia PostgreSQL
- **[CONFIGURACAO_TOKEN_ZAPSIGN.md](CONFIGURACAO_TOKEN_ZAPSIGN.md)** - Token ZapSign
- **[backend/CONFIGURACAO_ZAPSIGN.md](backend/CONFIGURACAO_ZAPSIGN.md)** - Uso da API

## ✅ Checklist de Setup

- [ ] Docker e Docker Compose instalados
- [ ] Repositório clonado
- [ ] `docker compose up --build` executado
- [ ] Serviços iniciados sem erros
- [ ] Superusuário criado
- [ ] Login no admin funcionando
- [ ] Primeiro documento criado
- [ ] Integração com ZapSign testada

## 🎉 Próximos Passos

1. **Explorar o Admin Django** em http://localhost:8000/admin
2. **Criar documentos** via API ou frontend
3. **Verificar análises de IA** nos documentos
4. **Configurar workflows no n8n** em http://localhost:5678
5. **Ler documentação da API ZapSign**: https://docs.zapsign.com.br/

---

**Divirta-se usando o ZapSign Challenge! 🚀**




