# 🐳 Guia de Configuração dos Containers Docker

Este guia mostra como configurar e executar todos os containers do projeto ZapSign Challenge usando Docker Compose.

## 📋 Pré-requisitos

- Docker Desktop instalado e rodando
- Docker Compose (incluído no Docker Desktop)
- Pelo menos 4GB de RAM disponível
- Portas 4200, 5433, 5678 e 8000 livres

## 🚀 Configuração Rápida

### 1. Navegar para o diretório ops
```bash
cd ops
```

### 2. Iniciar todos os containers
```bash
docker compose up --build
```

### 3. Aguardar inicialização completa
O processo pode levar 2-5 minutos na primeira execução.

## 🔧 Configuração Detalhada

### Opção 1: Execução Completa (Recomendada)
```bash
# Parar containers existentes (se houver)
docker compose down

# Remover volumes antigos (CUIDADO: apaga dados do banco!)
docker compose down -v

# Construir e iniciar todos os serviços
docker compose up --build -d

# Ver logs em tempo real
docker compose logs -f
```

### Opção 2: Execução por Serviços
```bash
# Iniciar apenas o banco de dados
docker compose up db -d

# Aguardar o banco estar saudável
docker compose logs db

# Iniciar o backend
docker compose up backend -d

# Iniciar o frontend
docker compose up frontend -d

# Iniciar o n8n
docker compose up n8n -d
```

## 📊 Verificar Status dos Containers

### Listar containers em execução
```bash
docker compose ps
```

### Ver logs de um serviço específico
```bash
# Logs do backend
docker compose logs -f backend

# Logs do banco de dados
docker compose logs -f db

# Logs do frontend
docker compose logs -f frontend

# Logs do n8n
docker compose logs -f n8n
```

### Verificar saúde dos serviços
```bash
# Status de saúde do PostgreSQL
docker compose exec db pg_isready -U zapsign

# Testar conexão com o backend
curl http://localhost:8000/api/companies/
```

## 🌐 URLs de Acesso

Após a inicialização, acesse:

| Serviço | URL | Credenciais |
|---------|-----|-------------|
| **Frontend Angular** | http://localhost:4200 | - |
| **Backend Django** | http://localhost:8000 | - |
| **Admin Django** | http://localhost:8000/admin | Criar via comando |
| **n8n** | http://localhost:5678 | admin / admin123 |
| **PostgreSQL** | localhost:5433 | zapsign / zapsign |

## 🔑 Configuração Inicial

### 1. Criar Superusuário Django
```bash
docker compose exec backend python manage.py createsuperuser
```

### 2. Configurar Empresa Padrão
```bash
docker compose exec backend python manage.py setup_company
```

### 3. Verificar Conexões
```bash
# Testar PostgreSQL
docker compose exec backend python test_db_connection.py

# Testar ZapSign
docker compose exec backend python test_zapsign_connection.py
```

## 🛠️ Comandos Úteis

### Gerenciamento de Containers
```bash
# Parar todos os serviços
docker compose down

# Parar e remover volumes (CUIDADO: apaga dados!)
docker compose down -v

# Reiniciar um serviço específico
docker compose restart backend

# Reconstruir um serviço
docker compose up --build backend -d
```

### Banco de Dados
```bash
# Acessar shell do PostgreSQL
docker compose exec db psql -U zapsign -d zapsign

# Backup do banco
docker compose exec db pg_dump -U zapsign zapsign > backup.sql

# Restaurar backup
docker compose exec -T db psql -U zapsign zapsign < backup.sql
```

### Desenvolvimento
```bash
# Executar comandos Django
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py makemigrations
docker compose exec backend python manage.py collectstatic

# Acessar shell do backend
docker compose exec backend bash

# Instalar dependências Python
docker compose exec backend pip install -r requirements.txt
```

## 🐛 Troubleshooting

### Problema: Container não inicia
```bash
# Ver logs detalhados
docker compose logs [nome_do_serviço]

# Verificar se as portas estão livres
netstat -an | findstr :8000
netstat -an | findstr :4200
netstat -an | findstr :5678
netstat -an | findstr :5433
```

### Problema: Erro de permissão
```bash
# No Windows, executar PowerShell como Administrador
# No Linux/Mac, usar sudo se necessário
```

### Problema: Banco de dados não conecta
```bash
# Verificar se o PostgreSQL está saudável
docker compose exec db pg_isready -U zapsign

# Ver logs do banco
docker compose logs db

# Reiniciar apenas o banco
docker compose restart db
```

### Problema: Frontend não carrega
```bash
# Verificar se o Angular está compilando
docker compose logs frontend

# Reconstruir o frontend
docker compose up --build frontend -d
```

### Problema: n8n não acessa
```bash
# Verificar logs do n8n
docker compose logs n8n

# Verificar se a porta 5678 está livre
netstat -an | findstr :5678
```

## 📈 Monitoramento

### Ver uso de recursos
```bash
# Uso de CPU e memória
docker stats

# Espaço em disco
docker system df
```

### Limpeza de recursos
```bash
# Remover containers parados
docker container prune

# Remover imagens não utilizadas
docker image prune

# Limpeza completa (CUIDADO!)
docker system prune -a
```

## 🔄 Atualizações

### Atualizar código
```bash
# Parar containers
docker compose down

# Fazer pull das mudanças do código
git pull

# Reconstruir e iniciar
docker compose up --build -d
```

### Atualizar dependências
```bash
# Backend
docker compose exec backend pip install -r requirements.txt --upgrade

# Frontend
docker compose exec frontend npm update
```

## 📝 Variáveis de Ambiente

### Arquivo .env (Opcional)
Crie um arquivo `.env` na pasta `ops/` para personalizar:

```env
# Django
DJANGO_SECRET_KEY=sua-chave-secreta-aqui
DEBUG=1

# ZapSign
ZAPSIGN_API_TOKEN=seu-token-zapsign-aqui

# OpenAI (opcional)
OPENAI_API_KEY=sua-chave-openai-aqui
```

## ✅ Verificação Final

Após a configuração, teste se tudo está funcionando:

1. **Frontend:** http://localhost:4200
2. **Backend:** http://localhost:8000/api/companies/
3. **n8n:** http://localhost:5678 (admin/admin123)
4. **Banco:** `docker compose exec db psql -U zapsign -d zapsign -c "SELECT 1;"`

Se todos os testes passarem, o sistema está configurado corretamente! 🎉

