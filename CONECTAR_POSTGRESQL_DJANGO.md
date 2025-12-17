# 🐘 Conectar PostgreSQL ao Django

Guia completo para conectar e configurar PostgreSQL com Django no projeto ZapSign.

## ✅ Configuração Atual

### **Credenciais PostgreSQL:**
```
Host: db (dentro do Docker) / localhost (externo)
Port: 5432
Database: zapsign
User: zapsign
Password: zapsign
```

### **Configuração Django (settings.py):**
```python
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "zapsign"),
        "USER": os.environ.get("POSTGRES_USER", "zapsign"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "zapsign"),
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}
```

## 🚀 Conectar PostgreSQL

### **Opção 1: Docker (Recomendado)**

```powershell
# 1. Navegar para pasta ops
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"

# 2. Iniciar PostgreSQL e Django
docker compose up --build
```

**O que acontece automaticamente:**
- ✅ PostgreSQL 15 inicia na porta 5432
- ✅ Banco de dados `zapsign` é criado
- ✅ Usuário `zapsign` com senha `zapsign` é configurado
- ✅ Django conecta automaticamente
- ✅ Migrações são aplicadas
- ✅ Empresa padrão é criada

### **Opção 2: PostgreSQL Local**

Se você preferir usar PostgreSQL instalado localmente:

```powershell
# 1. Instalar PostgreSQL 15+
# 2. Criar banco e usuário
psql -U postgres -c "CREATE DATABASE zapsign;"
psql -U postgres -c "CREATE USER zapsign WITH PASSWORD 'zapsign';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE zapsign TO zapsign;"

# 3. Configurar variáveis de ambiente
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"
$env:POSTGRES_DB="zapsign"
$env:POSTGRES_USER="zapsign"
$env:POSTGRES_PASSWORD="zapsign"

# 4. Executar Django
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_company
python manage.py runserver
```

## 🧪 Testar Conexão

### **Teste Automático:**

```powershell
# Navegar para backend
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\backend"

# Executar teste de conexão
python test_postgresql_connection.py
```

### **Teste Manual:**

```powershell
# 1. Verificar containers
docker compose ps

# 2. Testar conexão Django
docker compose exec backend python manage.py shell
# No shell Python:
# >>> from django.db import connection
# >>> with connection.cursor() as cursor:
# ...     cursor.execute("SELECT version();")
# ...     print(cursor.fetchone())

# 3. Testar PostgreSQL diretamente
docker compose exec db psql -U zapsign -d zapsign -c "SELECT version();"
```

## 📊 Verificar Status

### **1. Containers Rodando:**
```powershell
docker compose ps
```

**Resultado esperado:**
```
NAME                    IMAGE                    STATUS
zapsign-challenge-backend-1   zapsign-challenge-backend   Up
zapsign-challenge-db-1        postgres:15                 Up
```

### **2. Logs do PostgreSQL:**
```powershell
docker compose logs db
```

**Resultado esperado:**
```
db-1  | PostgreSQL init process complete; ready for start up.
db-1  | database system is ready to accept connections
```

### **3. Logs do Django:**
```powershell
docker compose logs backend
```

**Resultado esperado:**
```
backend-1  | Operations to perform:
backend-1  |   Apply all migrations: admin, auth, contenttypes, sessions, signatures
backend-1  | Running migrations:
backend-1  |   Applying signatures.0001_initial... OK
backend-1  | Starting development server at http://0.0.0.0:8000/
```

### **4. Tabelas Criadas:**
```powershell
docker compose exec db psql -U zapsign -d zapsign -c "\dt"
```

**Resultado esperado:**
```
                    List of relations
 Schema |            Name             | Type  | Owner
--------+-----------------------------+-------+-------
 public | signatures_company          | table | zapsign
 public | signatures_document         | table | zapsign
 public | signatures_signer           | table | zapsign
 public | django_migrations           | table | zapsign
 public | auth_user                   | table | zapsign
 public | django_admin_log            | table | zapsign
 public | django_content_type         | table | zapsign
 public | django_session              | table | zapsign
```

## 🔧 Comandos Úteis

### **Gerenciar Banco de Dados:**

```powershell
# Acessar PostgreSQL
docker compose exec db psql -U zapsign -d zapsign

# Backup do banco
docker compose exec db pg_dump -U zapsign zapsign > backup.sql

# Restaurar backup
docker compose exec -T db psql -U zapsign zapsign < backup.sql

# Ver logs do PostgreSQL
docker compose logs -f db
```

### **Gerenciar Django:**

```powershell
# Executar migrações
docker compose exec backend python manage.py migrate

# Criar migrações
docker compose exec backend python manage.py makemigrations

# Ver status das migrações
docker compose exec backend python manage.py showmigrations

# Shell Django
docker compose exec backend python manage.py shell

# Criar superusuário
docker compose exec backend python manage.py createsuperuser
```

### **Verificar Conexão:**

```powershell
# Teste de conexão
docker compose exec backend python test_postgresql_connection.py

# Teste de banco
docker compose exec backend python test_db_connection.py

# Verificar configuração
docker compose exec backend python manage.py diffsettings
```

## 🆘 Troubleshooting

### **Problema: "could not connect to server"**

```powershell
# Verificar se PostgreSQL está rodando
docker compose ps db

# Reiniciar PostgreSQL
docker compose restart db

# Ver logs
docker compose logs db
```

### **Problema: "database does not exist"**

```powershell
# Criar banco manualmente
docker compose exec db psql -U postgres -c "CREATE DATABASE zapsign;"
docker compose exec db psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE zapsign TO zapsign;"
```

### **Problema: "relation does not exist"**

```powershell
# Executar migrações
docker compose exec backend python manage.py migrate

# Verificar migrações
docker compose exec backend python manage.py showmigrations
```

### **Problema: "password authentication failed"**

```powershell
# Resetar senha
docker compose exec db psql -U postgres -c "ALTER USER zapsign PASSWORD 'zapsign';"
```

## 📈 Monitoramento

### **Verificar Performance:**

```sql
-- Conectar ao PostgreSQL
docker compose exec db psql -U zapsign -d zapsign

-- Ver conexões ativas
SELECT * FROM pg_stat_activity WHERE datname='zapsign';

-- Ver tamanho do banco
SELECT pg_size_pretty(pg_database_size('zapsign'));

-- Ver tabelas e tamanhos
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

### **Logs Úteis:**

```powershell
# Logs do PostgreSQL
docker compose logs -f db

# Logs do Django
docker compose logs -f backend

# Logs de ambos
docker compose logs -f
```

## ✅ Checklist de Verificação

- [ ] Container PostgreSQL rodando
- [ ] Container Django rodando
- [ ] Banco de dados `zapsign` criado
- [ ] Usuário `zapsign` configurado
- [ ] Migrações aplicadas
- [ ] Tabelas criadas
- [ ] Empresa padrão criada
- [ ] API Django respondendo
- [ ] Admin Django acessível

## 🎯 Próximos Passos

Após conectar PostgreSQL:

1. **Criar superusuário:**
   ```powershell
   docker compose exec backend python manage.py createsuperuser
   ```

2. **Acessar admin:**
   - URL: http://localhost:8000/admin
   - Login com credenciais criadas

3. **Testar API:**
   - URL: http://localhost:8000/api/
   - Verificar endpoints funcionando

4. **Criar dados de teste:**
   - Empresas
   - Documentos
   - Signatários

---

**💡 Execute `docker compose up --build` e o PostgreSQL será conectado automaticamente ao Django!**


