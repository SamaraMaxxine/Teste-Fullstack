# 🚀 Guia Rápido: Conectar PostgreSQL ao Django

## ✅ Configuração Corrigida

Corrigi a inconsistência na configuração do `docker-compose.yml`. Agora as credenciais estão alinhadas:

### **PostgreSQL:**
```
Database: zapsign
User: zapsign
Password: zapsign
Host: db
Port: 5432
```

### **Django:**
```
POSTGRES_DB: zapsign
POSTGRES_USER: zapsign
POSTGRES_PASSWORD: zapsign
POSTGRES_HOST: db
POSTGRES_PORT: 5432
```

## 🚀 Conectar PostgreSQL (Execute no PowerShell)

### **Passo 1: Navegar para pasta ops**
```powershell
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"
```

### **Passo 2: Iniciar PostgreSQL e Django**
```powershell
docker compose up --build
```

**O que acontece automaticamente:**
- ✅ PostgreSQL 15 inicia na porta 5432
- ✅ Banco de dados `zapsign` é criado
- ✅ Usuário `zapsign` com senha `zapsign` é configurado
- ✅ Django conecta automaticamente
- ✅ Migrações são aplicadas
- ✅ Empresa padrão é criada

## 🧪 Testar Conexão

### **Teste 1: Verificar Containers**
```powershell
docker compose ps
```

**Resultado esperado:**
```
NAME                    IMAGE                    STATUS
zapsign-challenge-backend-1   zapsign-challenge-backend   Up
zapsign-challenge-db-1        postgres:15                 Up
```

### **Teste 2: Testar PostgreSQL**
```powershell
docker compose exec db psql -U zapsign -d zapsign -c "SELECT version();"
```

**Resultado esperado:**
```
PostgreSQL 15.x on x86_64-pc-linux-gnu, compiled by gcc...
```

### **Teste 3: Testar Django**
```powershell
docker compose exec backend python manage.py shell
```

**No shell Python:**
```python
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT version();")
    print(cursor.fetchone())
```

### **Teste 4: Teste Automático**
```powershell
docker compose exec backend python test_postgresql_connection.py
```

## 📊 Verificar Status

### **1. Logs do PostgreSQL:**
```powershell
docker compose logs db
```

**Deve mostrar:**
```
db-1  | PostgreSQL init process complete; ready for start up.
db-1  | database system is ready to accept connections
```

### **2. Logs do Django:**
```powershell
docker compose logs backend
```

**Deve mostrar:**
```
backend-1  | Operations to perform:
backend-1  |   Apply all migrations: admin, auth, contenttypes, sessions, signatures
backend-1  | Running migrations:
backend-1  |   Applying signatures.0001_initial... OK
backend-1  | Starting development server at http://0.0.0.0:8000/
```

### **3. Tabelas Criadas:**
```powershell
docker compose exec db psql -U zapsign -d zapsign -c "\dt"
```

**Deve mostrar:**
```
                    List of relations
 Schema |            Name             | Type  | Owner
--------+-----------------------------+-------+-------
 public | signatures_company          | table | zapsign
 public | signatures_document         | table | zapsign
 public | signatures_signer           | table | zapsign
 public | django_migrations           | table | zapsign
 public | auth_user                   | table | zapsign
```

## 🔧 Comandos Úteis

### **Acessar PostgreSQL:**
```powershell
docker compose exec db psql -U zapsign -d zapsign
```

### **Backup do banco:**
```powershell
docker compose exec db pg_dump -U zapsign zapsign > backup.sql
```

### **Executar migrações:**
```powershell
docker compose exec backend python manage.py migrate
```

### **Criar superusuário:**
```powershell
docker compose exec backend python manage.py createsuperuser
```

### **Ver logs:**
```powershell
docker compose logs -f
```

## 🆘 Se Houver Problemas

### **Problema: "could not connect to server"**
```powershell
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
```

## ✅ Checklist de Verificação

- [ ] Container PostgreSQL rodando
- [ ] Container Django rodando
- [ ] Banco de dados `zapsign` criado
- [ ] Usuário `zapsign` configurado
- [ ] Migrações aplicadas
- [ ] Tabelas criadas
- [ ] Empresa padrão criada
- [ ] API Django respondendo em http://localhost:8000
- [ ] Admin Django acessível em http://localhost:8000/admin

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

## 📚 Documentação Completa

Para informações mais detalhadas, consulte:
- **[CONECTAR_POSTGRESQL_DJANGO.md](CONECTAR_POSTGRESQL_DJANGO.md)** - Guia completo
- **[CONFIGURACAO_POSTGRESQL.md](CONFIGURACAO_POSTGRESQL.md)** - Configuração PostgreSQL

---

**💡 Execute `docker compose up --build` e o PostgreSQL será conectado automaticamente ao Django!**


