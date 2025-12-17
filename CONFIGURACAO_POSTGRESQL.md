# 🐘 Guia de Conexão PostgreSQL

Este guia explica como conectar o PostgreSQL com o projeto ZapSign Challenge.

## 📋 Índice

1. [Opção 1: Docker (Recomendado)](#opção-1-docker-recomendado)
2. [Opção 2: PostgreSQL Local](#opção-2-postgresql-local)
3. [Opção 3: PostgreSQL Remoto](#opção-3-postgresql-remoto)
4. [Verificação da Conexão](#verificação-da-conexão)
5. [Comandos Úteis](#comandos-úteis)
6. [Troubleshooting](#troubleshooting)

---

## Opção 1: Docker (Recomendado)

### ✅ Mais Fácil e Rápido!

O projeto **já vem configurado** com PostgreSQL no Docker. Você não precisa instalar nada!

### Como Usar

```bash
# 1. Navegar para a pasta ops
cd ops

# 2. Iniciar todos os serviços (incluindo PostgreSQL)
docker compose up --build
```

### O que acontece automaticamente:

1. ✅ **PostgreSQL 15** é iniciado automaticamente
2. ✅ Banco de dados `zapsign` é criado
3. ✅ Usuário `zapsign` com senha `zapsign` é configurado
4. ✅ Porta **5432** é exposta para conexões externas
5. ✅ Health check garante que o banco está pronto antes do backend iniciar
6. ✅ Migrações Django são executadas automaticamente

### Credenciais Padrão (Docker)

```
Host: localhost (ou db dentro do Docker)
Port: 5432
Database: zapsign
User: zapsign
Password: zapsign
```

### Conectar com Cliente PostgreSQL

Você pode conectar com qualquer cliente PostgreSQL (DBeaver, pgAdmin, psql, etc):

```bash
# Usando psql
psql -h localhost -p 5432 -U zapsign -d zapsign

# Usando Docker
docker compose exec db psql -U zapsign -d zapsign
```

### Configuração no Docker

O arquivo `ops/docker-compose.yml` já está configurado:

```yaml
db:
  image: postgres:15
  environment:
    POSTGRES_DB: zapsign
    POSTGRES_USER: zapsign
    POSTGRES_PASSWORD: zapsign
  ports: ["5432:5432"]
  healthcheck:
    test: ["CMD-SHELL", "pg_isready -U zapsign"]
    interval: 5s
    timeout: 5s
    retries: 5
```

---

## Opção 2: PostgreSQL Local

Se você prefere usar uma instalação local do PostgreSQL:

### Passo 1: Instalar PostgreSQL

#### Windows
1. Baixe o instalador: https://www.postgresql.org/download/windows/
2. Execute o instalador e siga as instruções
3. Anote a senha do usuário `postgres`

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### macOS
```bash
# Usando Homebrew
brew install postgresql@15
brew services start postgresql@15
```

### Passo 2: Criar Banco de Dados e Usuário

```bash
# Conectar como superusuário
psql -U postgres

# No prompt do psql, executar:
CREATE DATABASE zapsign;
CREATE USER zapsign WITH PASSWORD 'zapsign';
GRANT ALL PRIVILEGES ON DATABASE zapsign TO zapsign;
ALTER DATABASE zapsign OWNER TO zapsign;

# Sair
\q
```

### Passo 3: Configurar Variáveis de Ambiente

#### Windows (PowerShell)
```powershell
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"
$env:POSTGRES_DB="zapsign"
$env:POSTGRES_USER="zapsign"
$env:POSTGRES_PASSWORD="zapsign"
```

#### Linux/macOS
```bash
export POSTGRES_HOST="localhost"
export POSTGRES_PORT="5432"
export POSTGRES_DB="zapsign"
export POSTGRES_USER="zapsign"
export POSTGRES_PASSWORD="zapsign"
```

Ou edite o arquivo `ops/env.local`:

```env
# Database Configuration
POSTGRES_DB=zapsign
POSTGRES_USER=zapsign
POSTGRES_PASSWORD=zapsign
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

### Passo 4: Executar Migrações

```bash
cd backend

# Instalar dependências (incluindo psycopg2-binary)
pip install -r requirements.txt

# Executar migrações
python manage.py migrate

# Criar empresa com token ZapSign
python manage.py setup_company

# Iniciar servidor
python manage.py runserver
```

---

## Opção 3: PostgreSQL Remoto

Para usar um banco de dados PostgreSQL remoto (AWS RDS, Azure, etc):

### Passo 1: Obter Credenciais

Você precisará:
- Host/Endpoint do banco
- Porta (geralmente 5432)
- Nome do banco de dados
- Usuário
- Senha

### Passo 2: Configurar Variáveis de Ambiente

Edite `ops/env.local`:

```env
# Database Configuration
POSTGRES_DB=seu_banco
POSTGRES_USER=seu_usuario
POSTGRES_PASSWORD=sua_senha_segura
POSTGRES_HOST=seu-servidor.rds.amazonaws.com
POSTGRES_PORT=5432
```

### Passo 3: Atualizar Docker Compose (se usar Docker)

Edite `ops/docker-compose.yml`:

```yaml
backend:
  environment:
    POSTGRES_DB: ${POSTGRES_DB}
    POSTGRES_USER: ${POSTGRES_USER}
    POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    POSTGRES_HOST: ${POSTGRES_HOST}
    POSTGRES_PORT: ${POSTGRES_PORT}
```

E remova ou comente o serviço `db` local:

```yaml
# Comentar ou remover:
# db:
#   image: postgres:15
#   ...
```

### Passo 4: Carregar Variáveis e Iniciar

```bash
cd ops

# Carregar arquivo .env
set -a
source env.local
set +a

# Iniciar apenas backend e frontend
docker compose up backend frontend
```

---

## Verificação da Conexão

### 1. Testar Conexão com psql

```bash
# Se usar Docker
docker compose exec db psql -U zapsign -d zapsign

# Se usar PostgreSQL local
psql -h localhost -p 5432 -U zapsign -d zapsign
```

### 2. Verificar no Django

```bash
# Acessar shell Django
docker compose exec backend python manage.py shell

# Ou localmente
python manage.py shell
```

No shell Python:
```python
from django.db import connection
from signatures.models import Company

# Testar conexão
with connection.cursor() as cursor:
    cursor.execute("SELECT version();")
    print(cursor.fetchone())

# Verificar modelos
print(Company.objects.count())
```

### 3. Script de Teste

Crie um arquivo `backend/test_db_connection.py`:

```python
#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.db import connection
from django.conf import settings

print("=" * 70)
print("TESTE DE CONEXÃO POSTGRESQL")
print("=" * 70)

# Mostrar configuração
print(f"\n✓ Host: {settings.DATABASES['default']['HOST']}")
print(f"✓ Port: {settings.DATABASES['default']['PORT']}")
print(f"✓ Database: {settings.DATABASES['default']['NAME']}")
print(f"✓ User: {settings.DATABASES['default']['USER']}")

# Testar conexão
try:
    with connection.cursor() as cursor:
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        print(f"\n✓ CONEXÃO ESTABELECIDA!")
        print(f"✓ PostgreSQL Version: {version}")
        
    # Listar tabelas
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema='public'
        """)
        tables = cursor.fetchall()
        print(f"\n✓ Tabelas no banco: {len(tables)}")
        for table in tables:
            print(f"  - {table[0]}")
            
    print("\n" + "=" * 70)
    print("✓ SUCESSO! PostgreSQL está conectado corretamente.")
    print("=" * 70)
    
except Exception as e:
    print(f"\n✗ ERRO: Não foi possível conectar ao PostgreSQL")
    print(f"✗ Detalhes: {e}")
    sys.exit(1)
```

Execute:
```bash
# No Docker
docker compose exec backend python test_db_connection.py

# Localmente
python backend/test_db_connection.py
```

---

## Comandos Úteis

### Gerenciamento do Banco (Docker)

```bash
# Iniciar apenas o PostgreSQL
docker compose up db

# Parar PostgreSQL
docker compose stop db

# Resetar banco de dados (CUIDADO: apaga todos os dados!)
docker compose down -v
docker compose up db

# Backup do banco
docker compose exec db pg_dump -U zapsign zapsign > backup.sql

# Restaurar backup
docker compose exec -T db psql -U zapsign zapsign < backup.sql

# Ver logs do PostgreSQL
docker compose logs db

# Acessar shell do container
docker compose exec db bash
```

### Migrações Django

```bash
# Criar novas migrações
python manage.py makemigrations

# Aplicar migrações
python manage.py migrate

# Ver status das migrações
python manage.py showmigrations

# Reverter migração
python manage.py migrate signatures 0001

# SQL de uma migração
python manage.py sqlmigrate signatures 0001
```

### Queries Úteis (psql)

```sql
-- Listar todas as tabelas
\dt

-- Descrever tabela
\d signatures_company

-- Ver tamanho do banco
SELECT pg_size_pretty(pg_database_size('zapsign'));

-- Listar conexões ativas
SELECT * FROM pg_stat_activity WHERE datname='zapsign';

-- Contar registros
SELECT COUNT(*) FROM signatures_document;

-- Ver última atividade
SELECT * FROM signatures_document ORDER BY created_at DESC LIMIT 5;
```

---

## Troubleshooting

### Problema: "FATAL: password authentication failed"

**Causa**: Senha incorreta ou usuário não existe

**Solução**:
```bash
# Resetar senha do usuário
docker compose exec db psql -U postgres -c "ALTER USER zapsign PASSWORD 'zapsign';"

# Ou recriar usuário
docker compose exec db psql -U postgres -c "DROP USER IF EXISTS zapsign; CREATE USER zapsign WITH PASSWORD 'zapsign'; GRANT ALL PRIVILEGES ON DATABASE zapsign TO zapsign;"
```

### Problema: "could not connect to server: Connection refused"

**Causa**: PostgreSQL não está rodando ou porta incorreta

**Solução**:
```bash
# Verificar se PostgreSQL está rodando
docker compose ps

# Verificar porta
netstat -an | findstr 5432  # Windows
netstat -an | grep 5432     # Linux/Mac

# Reiniciar serviço
docker compose restart db
```

### Problema: "database 'zapsign' does not exist"

**Causa**: Banco de dados não foi criado

**Solução**:
```bash
# Criar banco manualmente
docker compose exec db psql -U postgres -c "CREATE DATABASE zapsign;"

# Ou reiniciar containers
docker compose down -v
docker compose up --build
```

### Problema: "django.db.utils.OperationalError: FATAL: role does not exist"

**Causa**: Usuário do PostgreSQL não foi criado

**Solução**:
```bash
# Criar usuário
docker compose exec db psql -U postgres -c "CREATE USER zapsign WITH PASSWORD 'zapsign';"
docker compose exec db psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE zapsign TO zapsign;"
```

### Problema: Porta 5432 já está em uso

**Causa**: Outra instância do PostgreSQL está rodando

**Solução**:
```bash
# Opção 1: Parar PostgreSQL local
sudo systemctl stop postgresql  # Linux
brew services stop postgresql   # Mac

# Opção 2: Usar porta diferente no Docker
# Edite docker-compose.yml:
ports: ["5433:5432"]  # Mapear para porta 5433 no host

# E atualize a variável:
POSTGRES_PORT=5433
```

### Problema: Migrações não aplicam

**Causa**: Tabelas de migração corrompidas

**Solução**:
```bash
# Ver status
python manage.py showmigrations

# Fake migrações já aplicadas
python manage.py migrate --fake

# Ou resetar banco (CUIDADO: perde dados!)
docker compose down -v
docker compose up --build
```

### Problema: "psycopg2 not installed"

**Causa**: Driver PostgreSQL não instalado

**Solução**:
```bash
pip install psycopg2-binary
# Ou
pip install -r requirements.txt
```

---

## 📊 Clientes PostgreSQL Recomendados

### 1. **DBeaver** (Gratuito, Multi-plataforma)
- Download: https://dbeaver.io/
- Configuração:
  - Host: localhost
  - Port: 5432
  - Database: zapsign
  - User: zapsign
  - Password: zapsign

### 2. **pgAdmin** (Gratuito, Oficial)
- Download: https://www.pgadmin.org/
- Interface web ou desktop

### 3. **DataGrip** (Pago, JetBrains)
- Download: https://www.jetbrains.com/datagrip/
- IDE completa para banco de dados

### 4. **psql** (Linha de Comando)
- Já vem com PostgreSQL
- Mais rápido para queries simples

---

## 🔒 Segurança em Produção

Quando for para produção:

1. **Use senhas fortes**:
   ```env
   POSTGRES_PASSWORD=sua_senha_segura_aqui_com_caracteres_especiais
   ```

2. **Restrinja acesso**:
   ```yaml
   # Não exponha porta em produção
   # ports: ["5432:5432"]  # Comentar
   ```

3. **Use SSL**:
   ```python
   DATABASES = {
       'default': {
           'OPTIONS': {
               'sslmode': 'require',
           }
       }
   }
   ```

4. **Backup automático**:
   ```bash
   # Configurar cron job
   0 2 * * * docker compose exec db pg_dump -U zapsign zapsign > /backup/zapsign_$(date +\%Y\%m\%d).sql
   ```

---

## ✅ Checklist de Configuração

- [ ] PostgreSQL instalado ou Docker configurado
- [ ] Banco de dados `zapsign` criado
- [ ] Usuário `zapsign` configurado
- [ ] Variáveis de ambiente definidas
- [ ] Dependências Python instaladas (`psycopg2-binary`)
- [ ] Migrações executadas
- [ ] Conexão testada
- [ ] Empresa padrão criada

---

**🎉 Pronto! PostgreSQL está conectado ao seu projeto!**




