# 🚨 Solução: Erro de Migrações - "relation signatures_company does not exist"

## Problema Identificado

Você está enfrentando este erro:
```
django.db.utils.ProgrammingError: relation "signatures_company" does not exist
```

## Causa

O app `signatures` não tem migrações criadas, então as tabelas `signatures_company`, `signatures_document` e `signatures_signer` não existem no banco de dados.

## ✅ Soluções (Execute uma por vez)

### Solução 1: Rebuild Completo (Recomendado)

```powershell
# 1. Navegar para pasta ops
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"

# 2. Parar containers
docker compose down

# 3. Rebuild completo (isso criará as migrações automaticamente)
docker compose up --build
```

### Solução 2: Criar Migrações Manualmente

```powershell
# 1. Entrar no container backend
docker compose exec backend bash

# 2. Criar migrações do app signatures
python manage.py makemigrations signatures

# 3. Aplicar migrações
python manage.py migrate

# 4. Configurar empresa
python manage.py setup_company

# 5. Sair do container
exit
```

### Solução 3: Reset do Banco de Dados

```powershell
# CUIDADO: Isso apaga todos os dados!
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"

# Parar e remover volumes
docker compose down -v

# Rebuild
docker compose up --build
```

### Solução 4: Verificar e Corrigir Migrações

```powershell
# 1. Verificar status das migrações
docker compose exec backend python manage.py showmigrations

# 2. Se signatures não aparecer, criar migrações
docker compose exec backend python manage.py makemigrations signatures

# 3. Aplicar migrações
docker compose exec backend python manage.py migrate

# 4. Verificar novamente
docker compose exec backend python manage.py showmigrations
```

## 🔍 Verificar se Funcionou

### 1. Verificar Migrações
```powershell
docker compose exec backend python manage.py showmigrations
```

**Resultado esperado:**
```
signatures
 [X] 0001_initial
```

### 2. Verificar Tabelas no Banco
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
 public | auth_group                  | table | zapsign
 public | auth_permission             | table | zapsign
 public | auth_user_groups            | table | zapsign
 public | auth_user_user_permissions  | table | zapsign
```

### 3. Verificar Empresa Criada
```powershell
docker compose exec backend python manage.py setup_company
```

**Resultado esperado:**
```
✅ Empresa "Empresa Padrão" criada com sucesso (ID: 1)
✅ Token configurado: 82f65ffa-34b7-4041...
✅ URL Base ZapSign: https://sandbox.api.zapsign.com.br/api/v1
```

### 4. Testar API
```powershell
# Testar endpoint de empresas
curl http://localhost:8000/api/companies/
```

## 🧪 Diagnóstico Completo

Execute este script para verificar tudo:

```powershell
# 1. Verificar containers
docker compose ps

# 2. Verificar migrações
docker compose exec backend python manage.py showmigrations

# 3. Verificar tabelas
docker compose exec db psql -U zapsign -d zapsign -c "\dt"

# 4. Testar setup da empresa
docker compose exec backend python manage.py setup_company

# 5. Verificar logs
docker compose logs backend
```

## 📊 Status Esperado Após Correção

### Migrações:
```
admin
 [X] 0001_initial
 [X] 0002_logentry_remove_auto_add
 [X] 0003_logentry_add_action_flag_choices
auth
 [X] 0001_initial
 [X] 0002_alter_permission_name_max_length
 [X] 0003_alter_user_email_max_length
 [X] 0004_alter_user_username_opts
 [X] 0005_alter_user_last_login_null
 [X] 0006_require_contenttypes_0002
 [X] 0007_alter_validators_add_error_messages
 [X] 0008_alter_user_username_max_length
 [X] 0009_alter_user_last_name_max_length
 [X] 0010_alter_group_name_max_length
 [X] 0011_update_proxy_permissions
 [X] 0012_alter_user_first_name_max_length
contenttypes
 [X] 0001_initial
 [X] 0002_remove_content_type_name
sessions
 [X] 0001_initial
signatures
 [X] 0001_initial
```

### Tabelas:
- ✅ signatures_company
- ✅ signatures_document  
- ✅ signatures_signer
- ✅ auth_user
- ✅ django_migrations
- ✅ django_admin_log
- ✅ django_content_type
- ✅ django_session

### Empresa:
- ✅ "Empresa Padrão" criada
- ✅ Token ZapSign configurado
- ✅ ID: 1

## 🆘 Se Nada Funcionar

### Reset Total (CUIDADO: Apaga TODOS os dados!)

```powershell
# 1. Parar tudo
docker compose down -v --rmi all

# 2. Limpar cache
docker system prune -a

# 3. Rebuild completo
docker compose up --build
```

### Desenvolvimento Local (Sem Docker)

```powershell
# 1. Instalar PostgreSQL localmente
# 2. Criar banco zapsign
# 3. Instalar Python 3.11+

# 4. Backend
cd backend
pip install -r requirements.txt
python manage.py makemigrations signatures
python manage.py migrate
python manage.py setup_company
python manage.py runserver
```

## 📝 Logs para Debug

Se o problema persistir, execute e envie:

```powershell
# Logs do backend
docker compose logs backend > backend_logs.txt

# Status das migrações
docker compose exec backend python manage.py showmigrations > migrations_status.txt

# Tabelas do banco
docker compose exec db psql -U zapsign -d zapsign -c "\dt" > tables_status.txt
```

## ✅ Checklist de Verificação

- [ ] Container backend está UP
- [ ] Migrações do signatures aplicadas
- [ ] Tabelas signatures_* existem no banco
- [ ] Empresa padrão criada
- [ ] Token ZapSign configurado
- [ ] API responde em http://localhost:8000/api/
- [ ] Logs sem erros

## 🎯 Próximos Passos

Após resolver o problema:

1. **Criar superusuário:**
   ```powershell
   docker compose exec backend python manage.py createsuperuser
   ```

2. **Testar API:**
   ```powershell
   curl http://localhost:8000/api/companies/
   ```

3. **Acessar admin:**
   - URL: http://localhost:8000/admin
   - Login com superusuário criado

4. **Criar primeiro documento:**
   - Via API ou admin Django

---

**💡 A Solução 1 resolve 95% dos casos. Se não funcionar, tente a Solução 2.**


