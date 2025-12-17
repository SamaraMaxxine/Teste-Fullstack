# 🔧 Solução para Erro de Conexão com Banco de Dados

## 🚨 Problema Identificado

O erro que você está enfrentando é causado por uma **inconsistência na configuração do banco de dados**:

```
connection to server at "db" (172.18.0.3), port 5433 failed: Connection refused
```

### 🔍 Causa do Problema

1. **PostgreSQL** está configurado para rodar na porta **5432**
2. **Backend Django** está tentando se conectar na porta **5433**
3. **Credenciais** estão diferentes entre os serviços

## ✅ Solução Implementada

Já corrigi o arquivo `ops/docker-compose.yml` para resolver essas inconsistências:

### Antes (❌ Incorreto):
```yaml
# PostgreSQL
ports: ["5432:5432"]

# Backend
POSTGRES_DB: sistema_documentos
POSTGRES_USER: postgres
POSTGRES_PASSWORD: tH3neWl0g
POSTGRES_PORT: 5433  # ❌ Porta errada
```

### Depois (✅ Correto):
```yaml
# PostgreSQL
ports: ["5432:5432"]

# Backend
POSTGRES_DB: zapsign
POSTGRES_USER: zapsign
POSTGRES_PASSWORD: zapsign
POSTGRES_PORT: 5432  # ✅ Porta correta
```

## 🚀 Como Aplicar a Correção

### Opção 1: Via Terminal (Recomendado)

```bash
# 1. Navegar para a pasta ops
cd ops

# 2. Parar todos os containers e remover volumes
docker compose down -v

# 3. Reconstruir e iniciar containers
docker compose up --build

# 4. Verificar se está funcionando
docker compose ps
```

### Opção 2: Via PowerShell

```powershell
# 1. Navegar para a pasta ops
Set-Location ".\ops"

# 2. Parar containers
docker compose down -v

# 3. Reconstruir e iniciar
docker compose up --build

# 4. Verificar status
docker compose ps
```

### Opção 3: Via Docker Desktop

1. Abra o **Docker Desktop**
2. Vá para **Containers**
3. Pare todos os containers do projeto
4. Vá para **Volumes** e remova os volumes do projeto
5. Execute `docker compose up --build` na pasta `ops`

## 🔍 Verificação da Correção

Após aplicar a correção, você deve ver:

### 1. Containers Rodando
```bash
docker compose ps
```

**Saída esperada:**
```
NAME                IMAGE               STATUS
zapsign-db-1        postgres:15         Up (healthy)
zapsign-backend-1   backend:latest      Up
zapsign-frontend-1  frontend:latest     Up
zapsign-n8n-1       n8nio/n8n:latest    Up
```

### 2. Teste de Conexão
```bash
docker compose exec backend python test_db_connection.py
```

**Saída esperada:**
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

### 3. Migrações Django
```bash
docker compose exec backend python manage.py migrate
```

**Saída esperada:**
```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions, signatures
Running migrations:
  Applying signatures.0001_initial... OK
```

## 🎯 Próximos Passos

Após corrigir a conexão:

1. **Criar empresa padrão:**
   ```bash
   docker compose exec backend python manage.py setup_company
   ```

2. **Testar integração ZapSign:**
   ```bash
   docker compose exec backend python test_zapsign_connection.py
   ```

3. **Acessar aplicações:**
   - Frontend: http://localhost:4200
   - Backend: http://localhost:8000
   - n8n: http://localhost:5678

## 🆘 Se Ainda Houver Problemas

### Problema: "Port already in use"
```bash
# Verificar processos usando a porta
netstat -ano | findstr :5432

# Parar processo específico (substitua PID)
taskkill /PID <PID> /F
```

### Problema: "Container não inicia"
```bash
# Ver logs detalhados
docker compose logs backend
docker compose logs db

# Reconstruir do zero
docker compose down -v
docker system prune -f
docker compose up --build
```

### Problema: "Permission denied"
```bash
# No Windows, executar PowerShell como Administrador
# Ou usar WSL2 se disponível
```

## 📞 Suporte

Se o problema persistir:

1. Verifique os logs: `docker compose logs`
2. Confirme que o Docker está rodando
3. Verifique se as portas 5432, 8000, 4200, 5678 estão livres
4. Consulte o arquivo `TROUBLESHOOTING.md` para mais soluções

---

**Status**: ✅ **CORREÇÃO IMPLEMENTADA - APLIQUE OS COMANDOS ACIMA**


